// サンタの世界一周：3Dの画面。①そりのゲーム ②昼と夜の地球 ③世界地図 を、見ている所へ移しながら使いまわす
import { Cine, THREE } from '../../assets/cine/core.js';
import { useMats } from '../../assets/cine/mats.js';
import '../../assets/cine/sky.js';
import { Snd } from '../../assets/cine/sound.js';
import { tour } from '../../assets/cine/kit.js';
import { stages } from '../../assets/cine/stages.js';
import { Fly } from './fly.js';
import { Globe } from './globe.js';
import { Map3 } from './map3.js';
import { space } from '../taiyoukei-tsukuru/planet.js';
import { g as M } from './model.js';
const qs = new URLSearchParams(location.search), og = qs.get('og'), $ = i => document.getElementById(i), wt = (n = 0) => new Promise(r => setTimeout(r, n));
export const S = { auto: false, mode: 'fly', vf: 'side', ve: 'santa', vm: 'tilt' }, hooks = {}, set = {}, go = {}; export let c, snd, stg;
const W = {}, VK = { fly: 'vf', earth: 've', map: 'vm' }, X = () => W[S.mode]; let SPG = null, cut = true, hudM = '', inSet = 0, sv = null;
const NIGHT = { lift: [.004, .006, .014], gain: [1.0, 1.0, 1.03], sat: 1.10, con: .10, vig: .24 }, LK = { fly: { exposure: 1.08, bloom: .52, threshold: 1.15, fog: .0030 }, earth: { exposure: 1.0, bloom: .42, threshold: 1.2, fog: 0 }, map: { exposure: 1.0, bloom: .40, threshold: 1.2, fog: 0 } };
export async function boot() {
  const P = k => hooks.load?.(k), el = $('view3d'); c = new Cine(el, { fov: 30, near: .5, far: 4000, exposure: 1.08, bloom: .52, threshold: 1.15, ao: .75, aoR: .9, aoFar: 110, shadow: 2048, wide: .01, minDist: 3, maxDist: 260, minPh: -.10, maxPh: 1.5, grain: .014, look: NIGHT }); useMats(c); c.pre ||= []; c.scene.fog = new THREE.FogExp2(0x24386b, .003); P(.04); await wt(); let n = 0; const nx = () => (P(Math.min(.95, .06 + .042 * ++n)), wt());
  const F = W.fly = new Fly(c, M); await F.build(nx); await wt();
  snd = new Snd($('kSnd')); snd.bed('wind', { f: 420, q: .5, v: 0, lfo: 6, type: 'lowpass' });
  const more = async () => { const hold = async () => { await wt(20); while ((S.auto && !W.need) || M.playing) await wt(300); }, own = () => { for (const n in W) if (W[n].show) W[n].show(n === S.mode); }; SPG = new THREE.Group(); SPG.visible = false; c.scene.add(SPG); space(SPG); const E = new Globe(c, M); E.G.visible = false; await E.build(hold); W.earth = E; own(); const K = new Map3(c, M); K.G.visible = false; await K.build(hold); W.map = K; own(); };
  const cv = c.canvas; cv.tabIndex = 0; cv.setAttribute('aria-label', 'そりの画面。スペースキーか タップで プレゼントを落とします');
  cv.addEventListener('keydown', e => { const k = e.key, b = document.querySelectorAll(`#kAct [data-on=${S.mode}] button`)['123'.indexOf(k)]; if ('123'.includes(k) && b) b.click(); });
  cv.addEventListener('pointerdown', e => { if (S.mode === 'fly' && M.playing && !S.auto) M.press(e); }); c.tap(() => { if (S.auto) return void halt(); if (S.mode === 'fly' && M.demo) M.start(); });
  M.onStart = () => { if (S.auto) halt(); if (S.mode !== 'fly' && stg) stg.move(0); if (S.vf === 'near') { set.vf('side'); document.querySelectorAll('#kAct [data-on=fly] button').forEach((b, i) => { b.classList.toggle('on', !i); b.setAttribute('aria-pressed', !i); }); } cut = true; }; M.onCard = () => { $('stCard').classList.add('res'); };
  c.on(tick); c.onResize = () => { if (!inSet && X()) { X().key = ''; cut = true; } }; M.onReset = () => { };
  window.V = { S, c, M, W, set, go, halt, auto: start, setMode, hooks, cut: () => { cut = true; }, get stg() { return stg; }, get snd() { return snd; } }; setMode('fly');
  if (og) { if (og !== '1') { await more(); setMode(og); } else ogScene(); c.start(); return; } let ready = false; const slots = [...document.querySelectorAll('.cx-slot')]; stg = stages(c, el, slots.map(e => ({ slot: e, mode: e.dataset.m })), setMode, { busy: () => !ready || S.auto || M.playing }); stg.onMove = () => hooks.mark?.(); P(.98); await wt(); c.start(); P(1);
  (async () => { await wt(500); await more(); S.built = 1; for (let i = 1; i < stg.L.length; i++) { while (S.auto || M.playing) await wt(400); stg.poster(i); await wt(40); } ready = true; S.ready = 1; stg.ask(); })();
}
const seat = () => { const e = document.querySelector('.cx-slot'), h = document.querySelector('.site-header')?.offsetHeight || 56; scrollTo({ top: e.getBoundingClientRect().top + scrollY - h - 14, behavior: 'smooth' }); };
export function setMode(m) { if (!W[m]) return false; inSet = 1; c.free = null; S.mode = m; c.resize(); const L = LK[m]; for (const n in W) W[n].show(n === m); if (SPG) SPG.visible = m !== 'fly'; c.scene.fog.density = L.fog; c.look(NIGHT); c.o.exposure = L.exposure; c.o.bloom = L.bloom; c.o.threshold = L.threshold; c.o.ao = m === 'fly' ? .75 : m === 'map' ? .6 : 0; W[m].view = S[VK[m]]; W[m].key = ''; $('view3d').dataset.mode = m; $('view3d').dataset.vw = S[VK[m]]; hudM = ''; cut = true; hooks.mode?.(m); inSet = 0; return true; }
for (const m in VK) set[VK[m]] = v => { S[VK[m]] = v; if (W[m]) { W[m].view = v; W[m].key = ''; } if (S.mode === m) $('view3d').dataset.vw = v; };
const HN = { fly: ['', '', ''], earth: ['出発から', 'サンタのいる所', '日本時間'], map: ['日本時間', '24日の夜の町', '太陽が真上の所'] };
function tick(dt, t) {
  M.frame(dt); const m = S.mode, Y = X(), pl = m === 'fly' && M.playing && !S.auto; if (pl !== S.pl) { S.pl = pl; $('view3d').dataset.play = pl ? 1 : 0; c.canvas.style.touchAction = pl ? 'manipulation' : 'pan-y'; } c.noDrag = pl; if (Y) { Y.tick(dt, t, cut); cut = false; }
  if (hudM !== m) { hudM = m; document.querySelectorAll('#kHud small').forEach((e, i) => e.textContent = HN[m][i]); } if (m !== 'fly' && Y?.hud) hooks.hud?.(...Y.hud()); snd.vol('wind', m === 'fly' ? .16 : .05);
}
// ── 通し再生（いまの設定は、とっておいて元にもどす）
const to = (m, v) => { S[VK[m]] = v; if (S.mode !== m) setMode(m); else { W[m].view = v; W[m].key = ''; $('view3d').dataset.vw = v; } cut = true; };
const run = (u0, u1, s) => { M.GL.play = false; M.GL.u = u0; W.earth.auto = { a: u0, b: u1, s, t: 0 }; M.globeUi(); }, dir = d => { M.P.dir = d; M.P.night = M.K.NIGHT; M.GL.u = 0; M.calcUi(); }, HR = d => M.hh(M.hours(M.K.NIGHT, d).T);
const TR = tour(S, hooks, [
  { s: 6.4, a: '8頭のトナカイと、出発！', b: '最初は、南の島の夏の町', f: () => { M.fly(0, .4, 7); to('fly', 'near'); } },
  { s: 7.4, a: 'えんとつの手前で、落とす', b: 'プレゼントは、そりと同じ速さで前へ進みながら落ちます', f: () => { M.fly(1, 2.2, 7); to('fly', 'side'); } },
  { s: 6.4, a: 'さばくの 星の町', b: '夜のさばくは、冷えます', f: () => { M.fly(2, 1.6, 11); to('fly', 'side'); } },
  { s: 6.8, a: '北の国の森には、オーロラ', b: 'そりのうしろから見ると、つぎの家がよく見えます', f: () => { M.fly(3, 1.2, 5); to('fly', 'back'); } },
  { s: 6.4, a: '大きなビルの町で、世界一周', b: 'このゲームでは、6つの町の24軒にとどけます', f: () => { M.fly(5, 1.8, 9); to('fly', 'side'); } },
  { s: 9.0, a: `西へ飛ぶと、${M.K.NIGHT}時間の夜が${HR(1)}時間に`, b: '夜も、東から西へ動いていくので、いっしょに進めます', f: () => { dir(1); to('earth', 'santa'); run(.02, .98, 8.6); } },
  { s: 7.6, a: `東へ飛ぶと、${HR(-1)}時間で朝`, b: '朝に向かって進むので、夜がすぐに終わります', f: () => { dir(-1); to('earth', 'santa'); run(.02, .98, 7.2); } },
  { s: 8.6, a: '24日の夜は、東から西へ', b: '金色の柱が、いま24日の夜の町。赤は、もう25日の町', f: () => { M.M.live = false; M.M.play = false; to('map', 'tilt'); W.map.auto = { a: M.EVE0 + 10.5 * 36e5, b: M.EVE0 + 32 * 36e5, s: 8.2, t: 0 }; } }
], () => { M.all = false; fin(); });
const fin = () => { $('stWrap').dataset.auto = ''; for (const k in W) W[k].auto = null; if (sv) { M.dirSet(sv.m.P.dir); M.back(sv.m); for (const m in VK) { S[VK[m]] = sv.v[VK[m]]; if (W[m]) W[m].view = S[VK[m]]; } sv = null; } setMode(stg ? stg.L[stg.cur].mode : 'fly'); };
export async function start() { if (!S.built) { W.need = 1; hooks.say?.('じゅんび中です…', '地球と、世界地図を作っています'); for (let i = 0; i < 80 && !S.built; i++) await wt(250); hooks.say?.(''); if (!S.built) return; } if (S.auto) return; M.quitPlay(); if (stg && stg.cur !== 0) stg.move(0); setTimeout(seat, 30); sv = { m: M.save(), v: { vf: S.vf, ve: S.ve, vm: S.vm } }; M.all = true; $('stWrap').dataset.auto = '1'; TR.start(); hooks.mark?.(); } export { start as auto };
export const halt = () => { if (TR.stop()) { M.all = false; fin(); hooks.mark?.(); return true; } };
function ogScene() { M.fly(1, 3.4, 7); { const f = M.frame; M.frame = () => f(0); } W.fly.ogv = { tgt: [M.G.x + 15.6, 14.2, 0], dist: 52, th: -.17, ph: -.02, fov: 30 }; W.fly.noLab = 1; cut = true; }
