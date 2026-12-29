// 東京タイピング：3Dの画面。①走る電車 ②一周の競走 ③23区 を、見ている所へ移しながら使いまわす
import { Cine } from '../../assets/cine/core.js';
import { useMats } from '../../assets/cine/mats.js';
import { Sky } from '../../assets/cine/sky.js';
import { tour } from '../../assets/cine/kit.js';
import { stages } from '../../assets/cine/stages.js';
import { Folk, headG, HEADS } from '../manin-oshiai/folk.js';
import { mats } from './bits.js';
import { mk } from './town.js';
import { tmats, inLit } from './train.js';
import { RunScene } from './run.js';
import { MapScene } from './map.js';
import { g as M } from './model.js';
const qs = new URLSearchParams(location.search), og = qs.get('og'), $ = i => document.getElementById(i), wt = (n = 0) => new Promise(r => setTimeout(r, n));
export const S = { auto: false, mode: 'run', vr: 'side', vl: 'all', vw: 'tilt' }, hooks = {}, set = {}, go = {}; export let c, snd = null, stg;
const W = {}, VK = { run: 'vr', lab: 'vl', ward: 'vw' }; let inSet = 0, sky, hudM = '';
export async function boot() {
  const P = k => hooks.load?.(k), el = $('view3d'), lite = matchMedia('(max-width:640px)').matches; c = new Cine(el, { fov: 30, near: .14, far: 9000, exposure: .92, bloom: .34, threshold: 1.3, ao: .85, aoR: .9, aoFar: 130, shadow: 2048, wide: .01, minDist: 12, maxDist: 260, minPh: -.10, maxPh: 1.45, grain: .012 }); useMats(c); P(.04); await wt(); c.lite = lite;
  sky = new Sky(c, { sun: { el: 30, az: 34 }, turb: 2, clouds: .46, cirrus: .8, seed: 6, fog: .0012, fogH: .0035, ground: 0x807c70, area: 46, power: 1, envK: 1, drift: .0005 }); P(.10); await wt(); let n = 0; const nx = () => (P(Math.min(.94, .12 + .031 * ++n)), wt()), m = tmats(mk(c, mats()));
  const folk = new Folk(c, { rows: 60, max: 26, res: .036, lores: .050, lite: 1 }); inLit(folk.mat, .75); await folk.build(nx, { lods: [1], vars: [0, 1, 2, 3], heads: [0, 2, 3, 4], n: { b: 26, h: 26, g: 26 } }); const R = W.run = new RunScene(c, m, M, sky, folk); R.G.add(folk.G); await R.build(nx, lite);
  const cv = c.canvas; cv.tabIndex = 0; cv.setAttribute('aria-label', '3Dの画面。1〜5で見る所をえらぶ'); cv.addEventListener('keydown', e => { if (M.playing()) return; const b = document.querySelectorAll(`#kAct [data-on=${S.mode}] button`)['12345'.indexOf(e.key)]; if ('12345'.includes(e.key) && b) b.click(); });
  M.onScene = sc => { R.reset(sc); }; M.onMiss = () => R.miss(); M.onWord = (t, g) => R.word(t, g); if (M.sc) R.reset(M.sc);
  c.on(tick); c.onResize = () => { if (!inSet && W[S.mode]) { const k = c.cw + 'x' + c.ch; if (k !== S.sz) { S.sz = k; W[S.mode].key = ''; W[S.mode].cut = true; } } };
  window.V = { S, c, M, W, set, go, halt, auto: start, setMode, hooks, sky, get stg() { return stg; } }; setMode('run'); const more = async () => { const hold = async () => { await wt(20); while (S.auto && !W.need) await wt(300); }; for (const h of [0, 2, 3, 4]) { folk.add('h' + h + 0, headG(HEADS[h], 0), 14); await hold(); } const m2 = W.map = new MapScene(c, m, M, sky, R.town.LM); await m2.build(hold); for (const k of ['lab', 'ward']) W[k] = { show: v => m2.show(v, k), tick: (dt, t) => m2.tick(dt, t, S, k === 'lab' ? hooks.hud : null), set cut(v) { m2.cut = v; }, set key(v) { m2.key = v; } }; };
  if (og) { if (og !== '1') { await more(); setMode(og); } else ogScene(); c.start(); return; } let ready = false; const slots = [...document.querySelectorAll('.cx-slot')]; stg = stages(c, el, slots.map(e => ({ slot: e, mode: e.dataset.m })), setMode, { busy: () => !ready || S.auto || M.playing() }); stg.onMove = () => hooks.mark?.(); P(.98); await wt(); c.start(); P(1); S.ready = 1;
  (async () => { await wt(400); await more(); S.built = 1; for (let i = 1; i < stg.L.length; i++) { while (S.auto || M.playing()) await wt(400); stg.poster(i); await wt(40); } ready = true; S.all = 1; stg.ask(); })();
}
export function setMode(m) { if (!W[m]) return false; inSet = 1; c.free = null; c.noDrag = false; S.mode = m; c.resize(); for (const n of ['run', 'lab', 'ward']) if (n !== m) W[n]?.show(false); W[m].show(true); W[m].view = S[VK[m]]; W[m].key = ''; W[m].cut = true; $('view3d').dataset.mode = m; $('view3d').dataset.vw = S[VK[m]]; hudM = ''; hooks.mode?.(m); inSet = 0; return true; }
for (const m in VK) set[VK[m]] = v => { S[VK[m]] = v; if (W[m]) { W[m].view = v; W[m].key = ''; if (m === 'run') W[m].T = -1; } if (S.mode === m) $('view3d').dataset.vw = v; };
function tick(dt, t) { const m = S.mode; if (S.auto && m === 'lab' && !M.Lb.vis) { const L = M.Lb, x = Math.max(L.TA, L.TB); L.t = Math.min(L.t + dt * x / 6.4, x * 1.02); } if (m === 'run') { W.run.low = S.auto; W.run.tick(dt, t, M.state); } else W[m]?.tick(dt, t); void hudM; }
// ── 見どころの通し：お手本を、コースの途中から走らせる
let sv = null; const at = i => M.CUM[i];
const run = (vr, o) => () => { set.vr(vr); if (S.mode !== 'run') setMode('run'); M.show(o); }, day = (x, L, a, b, d) => { const s = (b - a) / d * L; return { t0: a - x / L * s, t1: a - x / L * s + s }; };
const TR = tour(S, hooks, [
  { s: 6.6, a: '正しく打つほど、電車が速くなる', b: 'つづけて30打で、1打の力が1.6倍に', f: run('side', { c: 'c', x: 1500, v: 30, c0: 0, gap: .19, sc: { t0: .32, t1: .42, sea: 0, wx: 0 } }) },
  { s: 5.2, a: 'まちがえると、ブレーキ', b: '「ふつう」では、1回で速さが65%に落ちます', f: () => { run('front', { c: 'c', x: 2300, v: 230, c0: 30, gap: .24, sc: { t0: .32, t1: .42, sea: 0, wx: 0 } })(); setTimeout(() => { if (S.auto && M.d3) M.d3.miss = 2; }, 1500); } },
  { s: 6, a: '30の駅を、本当の順番で通過', b: '駅と駅の間のきょりも、国の資料からの計算です', f: run('side', { c: 'e', x: at(28) - at(26) - 600, v: 210, c0: 20, gap: .27, sc: { t0: .15, t1: .28, sea: 1, wx: 0 } }) },
  { s: 6.4, a: '運転席から見る', b: 'まちがえるたびに、速度計の針が下がります', f: () => { run('cab', { c: 'c', x: 3000, v: 190, c0: 20, gap: .25, sc: { t0: .44, t1: .50, sea: 2, wx: 0 } })(); setTimeout(() => { if (S.auto && M.d3) M.d3.miss = 2; }, 3200); } },
  { s: 7.6, a: '走るほど、昼から夕方、夜へ', b: '一周チャレンジでは、朝の東京駅から夜の東京駅まで走ります', f: () => run('sky', { c: 'a', x: 4300, v: 230, c0: 30, gap: .27, sc: day(4300, M.CUM[6] || 1, .50, .80, 1900) })() },
  { s: 5.8, a: '車内から見る', b: 'つり革は、加速やブレーキに合わせてゆれます', f: () => { run('in', { c: 'a', x: 260, v: 200, c0: 20, gap: .25, sc: { t0: .78, t1: .82, sea: 3, wx: 1 } })(); setTimeout(() => { if (S.auto && M.d3) M.d3.miss = 3; }, 1700); } },
  { s: 6, a: '季節と天気は、走るたびに変わる', b: '桜・雨・もみじ・雪。町のあかりは、夜になるとつきます', f: run('front', { c: 'c', x: 4000, v: 230, c0: 30, gap: .26, sc: { t0: .92, t1: .97, sea: 2, wx: 2 } }) },
  { s: 7.4, get a() { const L = M.Lb; return L.rl ? '消して打ちなおすなら、どっちが先？' : '速さと正確さ、どっちが勝つ？'; }, get b() { const [A, B] = [M.Lb.A, M.Lb.B], p = v => +(v * 100).toFixed(1); return `赤 ${A[0]}打/分・正確さ${p(A[1])}%　青 ${B[0]}打/分・${p(B[1])}%`; }, f: () => { set.vl('all'); setMode('lab'); M.Lb.t = 0; } },
  { s: 4.6, get a() { const L = M.Lb, d = Math.abs(L.TA - L.TB); return d < 2 ? 'ほとんど同時に到着' : `${L.TA < L.TB ? '赤' : '青'}が ${M.tstr(d)} 速く到着`; }, get b() { return `一周の時間は、赤 ${M.tstr(M.Lb.TA)}、青 ${M.tstr(M.Lb.TB)}`; }, f: () => { set.vl(M.Lb.TA < M.Lb.TB ? 'red' : 'blue'); W.map.key = ''; } },
  { s: 6, a: '23区の名前も打てる', b: 'まちがえずに打った区には、色がつきます', f: () => { set.vw('tilt'); setMode('ward'); M.wardPick(3); setTimeout(() => S.auto && S.mode === 'ward' && M.wardPick(20), 2600); } },
], () => fin());
const fin = () => { if (sv) { for (const m in VK) { S[VK[m]] = sv.v[VK[m]]; if (W[m]) W[m].view = S[VK[m]]; } M.wardPick(sv.w); $('ttWi').innerHTML = sv.h; M.Lb.t = sv.t; sv = null; M.end(); } setMode(stg ? stg.L[stg.cur].mode : 'run'); };
export async function start() { if (S.auto || M.playing()) return; if (!S.built) { W.need = 1; hooks.say?.('じゅんび中です…', '競走の模型と、23区の地図を作っています'); for (let i = 0; i < 80 && !S.built; i++) await wt(250); hooks.say?.(''); if (!S.built || S.auto || M.playing()) return; } if (stg && stg.cur !== 0) stg.move(0); if (!M.Lb.cv) M.labGo(); sv = { v: { vr: S.vr, vl: S.vl, vw: S.vw }, w: M.wsel, h: $('ttWi').innerHTML, t: M.Lb.on ? 0 : M.Lb.t }; TR.start(); hooks.mark?.(); } export { start as auto };
export const halt = () => { if (TR.stop()) { fin(); hooks.mark?.(); return true; } }; export const home = () => { if (stg && stg.cur !== 0) stg.move(0); };
function ogScene() { M.show({ c: 'c', x: 1905, v: 150, c0: 0, gap: 9e9, sc: { t0: .30, t1: .34, sea: 0, wx: 0 } }); M.G.dn = 9e9; M.G.r.tick = () => {}; W.run.og = { tgt: [-6.4, 3.6, -1], dist: 33, th: .72, ph: .10, fov: 31 }; }
