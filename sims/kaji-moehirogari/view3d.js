// 家の火事：3Dの画面。①家（炎・煙・にげる人） ②ろうそく ③煙の中をにげる を、見ている所へ移しながら使いまわす
import { Cine, THREE } from '../../assets/cine/core.js';
import { useMats } from '../../assets/cine/mats.js';
import { Snd } from '../../assets/cine/sound.js';
import { tour } from '../../assets/cine/kit.js';
import { stages } from '../../assets/cine/stages.js';
import { House, LOOKS } from './house.js';
import { Candle, LOOKC } from './candle.js';
import { Escape, LOOKE } from './escape.js';
import { Human, PO } from './people.js';
import { g as M } from './model.js';
const qs = new URLSearchParams(location.search), og = qs.get('og'), $ = i => document.getElementById(i), wt = (n = 0) => new Promise(r => setTimeout(r, n));
export const S = { auto: false, mode: 'house', vh: 'all', sm: 'real', ve: 'side' }, hooks = {}, set = {}, go = {}; export let c, snd, stg;
const W = {}, st = M.st; let cut = true, hudM = '', inSet = 0, sv = null; const X = () => W[S.mode];
const LK = { house: { exposure: 1.0, bloom: .42, threshold: 1.25, look: LOOKS.night }, tri: { exposure: .98, bloom: .50, threshold: 1.2, look: LOOKC }, esc: { exposure: .92, bloom: .30, threshold: 1.35, look: LOOKE } };
export async function boot() {
  const P = k => hooks.load?.(k), el = $('view3d'); c = new Cine(el, { fov: 24, near: .15, far: 1500, exposure: 1, bloom: .42, threshold: 1.25, ao: .75, aoR: .4, aoFar: 45, shadow: 2048, wide: .01, minDist: 2.5, maxDist: 60, minPh: -.35, maxPh: 1.2, grain: .012, look: LOOKS.night }); useMats(c); P(.04); await wt(); let n = 0; const nx = () => (P(Math.min(.8, .06 + .085 * ++n)), wt());
  const hs = W.house = new House(c, M); await hs.build(nx); const hu = new Human({}), big = new Human({ like: hu.F, top: 0x2458c8, pants: 0x3a4150, hair: 0x1e1714, shoe: { color: 0x4a3a2e, sole: 0xd8d0c0, accent: 0x6a5646 }, grips: ['bar', 'bar'] }); big.S *= 1.09; big.F.root.scale.multiplyScalar(1); hs.people(hu, big); P(.9); await wt();
  const more = async () => { const hold = async () => { await wt(20); while (S.auto && !W.need) await wt(300); }; const C = new Candle(c, M); await C.build(hold); C.show(false); W.tri = C; const E = new Escape(c, M); await E.build(hold); E.people(hu, big, hs.ph); E.show(false); W.esc = E; };
  snd = new Snd($('kSnd')); snd.bed('fire', { f: 900, q: .4, v: 0, lfo: 9, type: 'bandpass' }); snd.bed('roar', { f: 120, q: .6, v: 0, lfo: 2.1, type: 'lowpass' }); snd.bed('night', { f: 4200, q: 6, v: 0, lfo: 5 }); snd.bed('water', { f: 1800, q: .6, v: 0, lfo: 6 });
  const cv = c.canvas; cv.tabIndex = 0; cv.setAttribute('aria-label', '3Dの画面。スペースではじめる・止める、1〜4で見る所をえらぶ'); cv.addEventListener('keydown', e => { const k = e.key; if (k === ' ') { e.preventDefault(); halt(); $(S.mode === 'esc' ? 'kjEgo' : 'kjPlay').click(); } else if (S.mode === 'house' && '1234'.includes(k)) { halt(); set.vh(['all', 'fire', 'stair', 'bed'][k - 1]); hooks.mark?.(); } });
  c.on(tick); c.onResize = () => { if (!inSet && X()) { X().key = ''; cut = true; } }; M.onReset = () => { cut = true; };
  window.V = { S, c, M, W, set, go, halt, auto: start, setMode, hooks, cut: () => { cut = true; }, get stg() { return stg; } }; setMode('house');
  if (og) { if (og !== '1') { await more(); setMode(og); } else ogScene(); c.start(); return; } let ready = false; const slots = [...document.querySelectorAll('.cx-slot')]; stg = stages(c, el, slots.map(e => ({ slot: e, mode: e.dataset.m })), setMode, { busy: () => !ready || S.auto }); stg.onMove = () => hooks.mark?.(); P(.98); await wt(); c.start(); P(1);
  (async () => { await wt(500); await more(); S.built = 1; for (let i = 1; i < stg.L.length; i++) { while (S.auto) await wt(400); stg.poster(i); await wt(40); } ready = true; S.ready = 1; stg.ask(); })();
}
const seat = () => { const e = document.querySelector('.cx-slot'), h = document.querySelector('.site-header')?.offsetHeight || 56; scrollTo({ top: e.getBoundingClientRect().top + scrollY - h - 14, behavior: 'smooth' }); };
export function setMode(m) { if (!W[m]) return false; inSet = 1; c.free = null; S.mode = m; c.resize(); const L = LK[m]; for (const n in W) if (W[n].show) W[n].show(n === m); const Y = W[m]; c.scene = Y.scene; c.sunL = Y.sun; c.look(L.look); c.o.exposure = L.exposure; c.o.bloom = L.bloom; c.o.threshold = L.threshold; if (m === 'house') { Y.view = S.vh; Y.sm = S.sm; } if (m === 'esc') Y.view = S.ve; $('view3d').dataset.mode = m; dv(); hudM = ''; cut = true; hooks.mode?.(m); inSet = 0; return true; }
const dv = () => { $('view3d').dataset.vh = W.house.view; }; set.vh = v => { S.vh = v; W.house.view = v; dv(); }; set.sm = v => { S.sm = v; W.house.sm = v; }; set.ve = v => { S.ve = v; if (W.esc) { W.esc.view = v; W.esc.key = ''; } };
const HN = { house: ['出火から', '火の強さ', 'いまのようす'], tri: ['燃える物', '酸素', '炎の大きさ'], esc: ['煙の下の高さ', '顔の高さ', '見える距離'] }; let bp = 0, ck = 0; const ui = {};
function tick(dt, t) {
  M.frame(dt); const m = S.mode, Y = X(); if (Y) { Y.au = S.auto; Y.tick(dt, t, cut); cut = false; } const s = M.sim.S, R = M.tri, k = M.escCalc();
  if (hudM !== m) { hudM = m; document.querySelectorAll('#kHud small').forEach((e, i) => e.textContent = HN[m][i]); }
  hooks.hud?.(...(m === 'house' ? [M.fmtT(s.t), M.fmtKW(s.hrr), M.phase()] : m === 'tri' ? [R.k === 'fuel' ? '取りのぞいた' : 'あり', R.k === 'o2' ? `約${R.o2.toFixed(1)}%` : `約${R.o2.toFixed(0)}%`, R.flame > .05 ? Math.round(R.flame * 100) + '%' : '消えた'] : [M.es.z.toFixed(2) + 'm', k.face + 'm', k.visibility == null ? '煙の下' : `約${k.visibility < 10 ? k.visibility.toFixed(1) : Math.round(k.visibility)}m`]));
  const lg = m === 'house' && M.phase().length > 9 ? '1' : ''; if (lg !== ui.lg) { ui.lg = lg; $('kHud').dataset.lg = lg; }
  const h = m === 'house', q = h && !s.ext ? Math.min(1, s.hrr / 900) : 0, on = st.run || h; snd.vol('fire', on ? (q ? .05 + .22 * q : 0) : 0); snd.vol('roar', on ? .5 * q : 0); snd.vol('night', h && s.t <= 0 ? .012 : 0); snd.vol('water', m === 'tri' && R.k === 'heat' && R.t < 1.6 ? .16 : 0);
  if (dt > 0 && h && W.house.ring && st.run && t - bp > .24) { const i = Math.floor(t / .24) % 6; bp = t; if (i < 3) snd.note(1980, { dur: .13, v: .035 }); } if (dt > 0 && q > .02 && t > ck) { ck = t + .06 + Math.random() * .5 / (q + .3); snd.hit({ f: 900 + Math.random() * 900, to: 300, dur: .025, v: .05 + .08 * q }); }
}
// ── 通し再生：数字は、このページの計算から作る（いまの設定は、とっておいて元にもどす）
const put = (o, sec) => { M.put(o); if (sec) M.go(sec); cut = true; }, to = (m, v) => { if (v) Object.assign(S, v); if (S.mode !== m) setMode(m); else { if (m === 'house') { W.house.view = S.vh; W.house.sm = S.sm; dv(); } else if (m === 'esc') { W.esc.view = S.ve; W.esc.key = ''; } } }, base = { origin: 'stove', door: false, window: false, alarm: true, fuel: 1, speed: 10 };
const calc = o => M.runOnly({ ...base, ...o }), R1 = calc({}), R2 = calc({ door: true }), f1 = M.fmtT(R1.noticeAt), f2 = M.fmtT(R1.flashoverAt), T2 = Math.round(R1.stairBlockedAt || R1.flashoverAt), sameT = Math.round(R1.flashoverAt + 12);
const TR = tour(S, hooks, [
  { s: 5.2, a: 'もし、夜にストーブから火が出たら', b: '1階の居間。2階では、家の人がねています', f: () => { put(base, 0); to('house', { vh: 'fire', sm: 'real' }); st.run = true; } },
  { s: 6.6, a: '煙は、炎より先に広がる', b: '熱い煙は天井にたまって、階段を上がります', f: () => { put(base, Math.max(1, R1.noticeAt - 22)); to('house', { vh: 'all' }); st.run = true; st.speed = 6; } },
  { s: 5.6, a: `警報器が鳴って、${f1}で気づいた`, b: '「火事だー！」と、大きな声で知らせます', f: () => { put(base, R1.noticeAt + .5); to('house', { vh: 'bed' }); st.run = true; st.speed = 2; } },
  { s: 7.0, a: '姿勢を低くして、階段から外へ', b: '外に出たら119番。中には、もどりません', f: () => { put(base, R1.noticeAt + 5.5); to('house', { vh: 'stair' }); st.run = true; st.speed = 4.6; } },
  { s: 7.0, a: `${f2}で、部屋全体が燃え上がる`, b: 'フラッシュオーバー。天井は約600℃', f: () => { put(base, R1.flashoverAt - 14); to('house', { vh: 'all' }); st.run = true; st.speed = 7; } },
  { s: 6.8, a: 'もし、ドアを閉めていたら', b: R2.stairBlockedAt == null ? `同じ${M.fmtT(sameT)}でも、2階へ上がる煙が少ない` : '2階へ上がる煙を、おそくできます', f: () => { put({ ...base, door: true }, sameT); to('house', { vh: 'all' }); st.run = true; st.speed = 1; } },
  { s: 7.6, a: '酸素がへると、火は消える', b: '燃える物・酸素・熱。1つ欠けると、燃え続けられません', f: () => { to('tri'); M.triSet('o2'); } },
  { s: 5.8, a: '煙の中で立つと、先が見えない', b: 'こい煙（減光係数2）では、見える距離は約1m', f: () => { M.escSet({ z: .85, cs: 2, p: 0, r: 'stairs' }); to('esc', { ve: 'eye' }); } },
  { s: 7.6, a: '煙の下まで下がると、道が見える', b: 'はって進んで、出口へ', f: () => { M.escSet({ z: .85, cs: 2, p: 2, r: 'stairs' }); M.escGo(); } }
], () => fin());
const fin = () => { if (sv) { M.back(sv.m); Object.assign(S, sv.v); sv = null; } W.house.view = S.vh; W.house.sm = S.sm; if (W.esc) W.esc.view = S.ve; setMode(stg ? stg.L[stg.cur].mode : 'house'); hooks.tourEnd?.(); }; void T2; void PO; void THREE;
export async function start() { if (!S.built) { W.need = 1; hooks.say?.('じゅんび中です…', 'ろうそくと、煙のろうかを作っています'); for (let i = 0; i < 60 && !S.built; i++) await wt(250); hooks.say?.(''); if (!S.built) return; } if (S.auto) return; if (stg && stg.cur !== 0) stg.move(0); setTimeout(seat, 30); sv = { m: M.save(), v: { vh: S.vh, sm: S.sm, ve: S.ve } }; TR.start(); hooks.mark?.(); } export { start as auto };
export const halt = () => { if (TR.stop()) { fin(); hooks.mark?.(); return true; } };
function ogScene() { put(base, R1.flashoverAt - 1); W.house.ogv = { tgt: [6.55, 2.95, 1.2], dist: 28.5, th: .16, ph: .12, fov: 24 }; W.house.lb2 = false; S.auto = false; W.house.noLab = 1; setMode('house'); }
