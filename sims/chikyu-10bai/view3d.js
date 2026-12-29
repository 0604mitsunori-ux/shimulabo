// 地球が10倍：3Dの画面。①宇宙 ②ジャンプ・ボール ③体重計 ④ロケット ⑤地平線 を、見ている所へ移しながら使いまわす
import { Cine, THREE, clamp } from '../../assets/cine/core.js';
import { useMats } from '../../assets/cine/mats.js';
import { Snd } from '../../assets/cine/sound.js';
import { tour } from '../../assets/cine/kit.js';
import { stages } from '../../assets/cine/stages.js';
import { Space } from './space.js';
import { Ground } from './ground.js';
import { Horizon } from './horizon.js';
import { g as M } from './model.js';
const qs = new URLSearchParams(location.search), og = qs.get('og'), $ = i => document.getElementById(i), wt = (n = 0) => new Promise(r => setTimeout(r, n));
export const S = { auto: false, mode: 'main', vm: 'both', vj: 'all', vh: 'side' }, hooks = {}, set = {}, go = {}; export let c, snd, stg;
const W = {}, OF = { main: 'space', rocket: 'space', jump: 'ground', ball: 'ground', scale: 'ground', hor: 'hor' }, st = M.st, an = M.an; let cut = true, hudM = '', inSet = 0, sv = null; const tall = () => c.cw / c.ch < 1.12, X = () => W[OF[S.mode]];
const LK = { space: { exposure: .96, bloom: .55, threshold: 1.15, look: { lift: [.003, .005, .012], gain: [1.02, 1, 1], sat: 1.10, con: .12, vig: .24 } }, ground: { exposure: .90, bloom: .30, threshold: 1.3, look: { lift: [.006, .008, .010], gain: [1.02, 1, .98], sat: 1.12, con: .10, vig: .16 } }, hor: { exposure: .92, bloom: .42, threshold: 1.2, look: { lift: [.004, .006, .012], gain: [1.02, 1, 1], sat: 1.10, con: .10, vig: .18 } } };
export async function boot() {
  const P = k => hooks.load?.(k), el = $('view3d'); c = new Cine(el, { fov: 26, near: .5, far: 5000, exposure: .96, bloom: .55, threshold: 1.15, ao: .7, aoR: .5, aoFar: 60, shadow: 2048, wide: .01, minDist: 6, maxDist: 60, minPh: -1.2, maxPh: 1.3, grain: .012, look: LK.space.look }); useMats(c); P(.04); await wt();
  const env = (s, col, k) => { const b = c.scene; c._env = null; c.scene = s; c.env(col, k); c._env = null; c.scene = b; };
  const sp = W.space = new Space(c, M); await sp.build(k => (P(.05 + k * .85), wt())); env(sp.scene, [0x2a3f6e, 0x8fa6cc, 0x10182c], .8);
  const more = async () => { let gs = new THREE.Scene(), gl = null; const on = f => { const b = c.scene, s = c.sunL, e = c._env; c.scene = gs; c.sunL = gl; c._env = null; f(); gl = c.sunL; c.scene = b; c.sunL = s; c._env = e; }, hold = async () => { await wt(20); while (S.auto && !W.need) await wt(300); }; const G = new Ground(c, M); await G.build(hold, on); G.show(false); W.ground = G; const H = new Horizon(c, M); await H.build(hold); env(H.scene, [0x7fb4ff, 0xbcd9f5, 0x1c5a78], .9); H.show(false); W.hor = H; };
  snd = new Snd($('kSnd')); snd.bed('wind', { f: 520, q: .5, v: 0, lfo: .13, type: 'lowpass' }); snd.bed('sea', { f: 420, q: .5, v: 0, lfo: .16, type: 'lowpass' }); snd.bed('jet', { f: 150, q: .7, v: 0, lfo: 7 }); snd.bed('space', { f: 70, q: .8, v: 0, type: 'lowpass' });
  const cv = c.canvas; cv.tabIndex = 0; cv.setAttribute('aria-label', '3Dの画面。左右の矢印で地球の大きさ、スペースで一時停止'); cv.addEventListener('keydown', e => { const k = e.key, d = k === 'ArrowRight' || k === 'ArrowUp' ? 1 : k === 'ArrowLeft' || k === 'ArrowDown' ? -1 : 0; if (d) { e.preventDefault(); halt(); M.setK(st.k * Math.pow(100, d * .02)); } else if (k === ' ') { e.preventDefault(); halt(); $('ckPlay').click(); } });
  M.onHit = h => { if (S.mode === 'main') W.space.burst(W.space.rr || 2); snd.note(h === 'max' ? 880 : 660, { dur: .6, v: .12 }); }; M.onSnap = () => { cut = true; }; c.on(tick); c.onResize = () => { if (!inSet && X()) { X().enter(S.mode, tall()); cut = true; } };
  window.V = { S, c, M, W, set, go, halt, auto: start, setMode, hooks, get stg() { return stg; } }; setMode('main');
  if (og) { if (og !== '1') { await more(); setMode(og); } else ogScene(); c.start(); return; } let ready = false; const slots = [...document.querySelectorAll('.cx-slot')]; stg = stages(c, el, slots.map(e => ({ slot: e, mode: e.dataset.m })), setMode, { busy: () => !ready || S.auto }); stg.onMove = () => hooks.mark?.(); P(.98); await wt(); c.start(); P(1);
  (async () => { await wt(500); await more(); S.built = 1; for (let i = 1; i < stg.L.length; i++) { while (S.auto) await wt(400); stg.poster(i); await wt(40); } ready = true; S.ready = 1; stg.ask(); })();
}
// 通しを始めるとき、上に止まっている大きさのつまみの下に、画面全体が見えるように送る
const seat = () => { const e = document.querySelector('.cx-slot'), b = $('ckBar').getBoundingClientRect().height, h = document.querySelector('.site-header')?.offsetHeight || 56; scrollTo({ top: e.getBoundingClientRect().top + scrollY - h - b - 14, behavior: 'smooth' }); };
export function setMode(m) { if (!W[OF[m]]) return false; inSet = 1; c.free = null; S.mode = M.on = m; c.resize(); const Y = X(), k = OF[m], L = LK[k]; for (const n in W) if (W[n].show) W[n].show(n === k); c.scene = Y.scene; c.sunL = Y.sun; c.look(L.look); c.o.exposure = L.exposure; c.o.bloom = L.bloom; c.o.threshold = L.threshold; Y.V = m === 'main' ? S.vm : m === 'jump' ? S.vj : m === 'hor' ? S.vh : null; $('view3d').dataset.mode = m; hudM = ''; cut = true; Y.au = S.auto; Y.enter(m, tall()); hooks.mode?.(m); inSet = 0; return true; }
const vw = (k, m) => v => { S[k] = v; if (S.mode === m && X()) { c.free = null; X().view = v; } }; set.vm = vw('vm', 'main'); set.vj = vw('vj', 'jump'); set.vh = vw('vh', 'hor');
let jl = 0; const HN = { main: ['地球の大きさ', '直径', '表面の重力'], jump: ['ジャンプの高さ', '空中にいる時間', '重力'], ball: ['ボールのとぶ距離', 'とんでいる時間', '重力'], scale: ['体重計の数字', '地球での体重', '重力'], rocket: ['打ち上げの速さ', '飛び出すのに必要', 'いまの速さ'], hor: ['地平線まで', 'いまの地球なら', '空気の層のめやす'] };
function tick(dt, t) {
  M.frame(dt); const m = S.mode, Y = X(), pj = M.jp.ev, pb = M.bp.ev; if (Y) { Y.tick(dt, t, cut); cut = false; } const cm = M.now(), bai = M.bai(cm.gravityRatio), n = v => M.nf(v, 1);
  if (hudM !== m) { hudM = m; document.querySelectorAll('#kHud small').forEach((e, i) => e.textContent = HN[m][i]); } const v = W.space.v; hooks.hud?.(...(m === 'main' ? [M.kTxt(an.kd), M.fkm(cm.diameterKm), bai] : m === 'jump' ? [M.fm(cm.jumpM), M.fsec(cm.jumpAirSec), bai] : m === 'ball' ? [M.fm(cm.ballM), M.fsec(cm.ballAirSec), bai] : m === 'scale' ? [n(cm.weightKg) + 'kg', st.w + 'kg', bai] : m === 'rocket' ? [`秒速${n(M.VE)}km`, `秒速${n(cm.escapeKms)}km`, v == null ? '宇宙へ' : v !== v ? '―' : `秒速${n(v)}km`] : ['約' + M.fkm(cm.horizonKm), '約' + M.fkm(Math.sqrt(2 * M.RM * M.EYE)), '約' + M.fkm(cm.scaleHeightKm)])); hooks.data?.(m === 'jump' ? M.tagJ(cm) : m === 'ball' ? M.tagB(cm) : '');
  const G = OF[m] === 'ground', up = m === 'rocket' && W.space.ph === 'up' && M.rk.t < 2 && !st.paused; snd.vol('wind', G ? .07 : 0); snd.vol('sea', m === 'hor' ? .14 : 0); snd.vol('space', OF[m] === 'space' ? .10 : 0); snd.vol('jet', up ? .5 : 0); if (dt > 0 && t - jl > .2) { if (m === 'jump' && pj) { jl = t; snd.hit({ f: 130, to: 60, dur: .22, v: .3 }); } if (m === 'ball' && pb) { jl = t; snd.hit({ f: 220, to: 90, dur: .16, v: .25 }); snd.note(784, { dur: .4, v: .08 }); } } void clamp;
}
// ── 通し再生：数字は、このページの計算から作る
const A = M.calc(10, 'A'), B = M.calc(10, 'B'), E1 = M.calc(1, 'A'), to = (k, md, snap) => { st.mode = md; M.setK(k); if (snap) { an.kd = an.kc = st.k; an.mix = md === 'B' ? 1 : 0; M.jp.vh = 1e-3; M.bp.vw = 1e-3; an.shake = 0; } M.touch(); }, sc = (m, v, k, md, snap = true) => { if (v) S[{ main: 'vm', jump: 'vj', hor: 'vh' }[m]] = v; to(k, md, snap); if (snap) fitNow(); setMode(m); M.jp.t = M.bp.t = M.rk.t = 0; }, fitNow = () => { const cm = M.now(); M.jp.vh = Math.max(7.5, cm.jumpM * 1.22 + 2.5); M.bp.vw = Math.max(8, cm.ballM * 1.2, st.ball * 1.12); M.rk.top = cm.rocketEscapes ? 3.2 : cm.rocketMaxKm / cm.radiusKm * 1.35; };
const TR = tour(S, hooks, [
  { s: 4.6, a: `いまの地球は、直径 約${M.fkm(E1.diameterKm)}`, b: 'この地球が、もし10倍の大きさになったら？', f: () => sc('main', 'both', 1, 'A') },
  { s: 6.4, a: '10倍になると、土星よりも大きい', b: `直径 約${M.fkm(A.diameterKm)}。点線が、いまの地球`, f: () => { to(10, 'A'); } },
  { s: 5.6, a: '同じ縮尺で、惑星とくらべると', b: '木星（地球の約11.2倍）まで、あと少し', f: () => { S.vm = 'line'; W.space.view = 'line'; } },
  { s: 6.0, a: `同じ岩のままなら、重力も${M.bai(A.gravityRatio)}`, b: `${M.fm(A.jumpEarthM)}とべた人が、${M.fm(A.jumpM)}しかとべません`, f: () => sc('jump', 'near', 10, 'A') },
  { s: 5.4, a: `体重計の数字は、${M.nf(A.weightEarthKg, 1)}kg → ${M.nf(A.weightKg, 1)}kg`, b: '体の重さは同じでも、強く引っぱられます', f: () => sc('scale', null, 10, 'A') },
  { s: 7.4, a: 'ロケットも、もどってきてしまう', b: `飛び出すには、秒速${M.nf(A.escapeKms, 1)}kmが必要です`, f: () => sc('rocket', null, 10, 'A') },
  { s: 6.4, a: '重さはそのままで、ふくらんだら？', b: '中身がスカスカで、重力は弱くなります', f: () => { sc('main', 'cut', 1, 'B'); to(10, 'B'); } },
  { s: 7.2, a: `重力は${M.bai(B.gravityRatio)}。ジャンプで${M.fm(B.jumpM)}！`, b: '高さ5mの木も、ビルの高さも、こえてしまいます', f: () => sc('jump', 'all', 10, 'B') },
  { s: 6.0, a: `${M.fm(B.ballEarthM)}投げられる人のボールは、${M.fm(B.ballM)}先へ`, b: '落ちるまでに、とても長い時間がかかります', f: () => sc('ball', null, 10, 'B') },
  { s: 7.6, a: `地平線は、約${M.fkm(A.horizonKm)}先まで遠くなる`, b: `いまの地球では、約${M.fkm(E1.horizonKm)}。大きいほど、地面が平らに見えます`, f: () => { sc('hor', 'side', 1, 'A'); to(10, 'A'); } }
], () => fin());
const fin = () => { if (sv) { Object.assign(st, sv.st); Object.assign(S, sv.v); sv = null; an.kd = an.kc = st.k; an.mix = st.mode === 'B' ? 1 : 0; an.shake = 0; fitNow(); } setMode(stg ? stg.L[stg.cur].mode : 'main'); M.touch(); hooks.tourEnd?.(); };
export async function start() { if (!S.built) { W.need = 1; hooks.say?.('じゅんび中です…', '野原と海を作っています'); for (let i = 0; i < 60 && !S.built; i++) await wt(250); hooks.say?.(''); if (!S.built) return; } if (S.auto) return; if (stg && stg.cur !== 0) stg.move(0); setTimeout(seat, 30); sv = { st: { ...st, tour: false }, v: { vm: S.vm, vj: S.vj, vh: S.vh } }; Object.assign(st, { tour: false, paused: false, jump: .30, ball: 20, w: 30 }); TR.start(); hooks.mark?.(); } export { start as auto };
export const halt = () => { if (TR.stop()) { fin(); hooks.mark?.(); return true; } };
function ogScene() { to(10, 'A', true); an.T = 3; S.vm = 'both'; W.space.og = 1; setMode('main'); }
