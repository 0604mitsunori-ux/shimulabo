// りんごができるまで：3Dの画面。①畑の1年 ②花→実の断面 ③種・接ぎ木 を、見ている所へ移しながら使いまわす。進み方は model.js（元のページの計算）
import { Cine, THREE, V3, clamp, lerp, damp, smooth, reduced } from '../../assets/cine/core.js';
import { Snd } from '../../assets/cine/sound.js';
import { tour, qs } from '../../assets/cine/kit.js';
import { useMats } from '../../assets/cine/mats.js';
import { stages } from '../../assets/cine/stages.js';
import { Orchard } from './orchard.js';
import { Cut } from './cut.js';
import { Graft } from './graft.js';
import { g as M } from './model.js';
const og = qs.get('og'), $ = i => document.getElementById(i), nx = () => new Promise(r => setTimeout(r));
export const S = { auto: false, cam: 'all', mode: 'main' }, hooks = {}, set = {}; export let c, snd, stg, O, cut, gra;
let scS, hud = '', an = null; const mob = () => c.cw < 560, MODES = {};
export async function boot() {
  const P = k => hooks.load?.(k), el = $('view3d'); c = new Cine(el, { fov: 38, look: { lift: [.003, .004, .008], gain: [1.03, 1, .97], sat: 1.14, con: .15, vig: .26 }, near: .04, far: 700, bloom: .36, threshold: 1.25, ao: .9, aoR: .3, aoFar: 24, shadow: 2048, wide: 1.35, squeeze: .5, dof: 0, minDist: .45, maxDist: 24, minPh: -.5, maxPh: 1.2, grain: .008 }); useMats(c); scS = c.scene; c.pre ||= []; P(.04); await nx();
  O = new Orchard(c, M); await O.build(P); M.ev = (a, b) => O.ev(a, b); c._sl = c.sunL; const E = studio();
  snd = new Snd($('kSnd')); snd.bed('wind', { f: 420, q: .5, v: 0, lfo: .13 }); snd.bed('bee', { f: 235, q: 9, v: 0, lfo: 7 }); O.onPick = () => { snd.hit({ f: 900, to: 340, dur: .07, v: .22, q: 2 }); snd.note(420, { to: 250, dur: .12, v: .14, type: 'triangle', delay: .85 }); }; O.onDrop = () => { if (Math.random() < .35) snd.hit({ f: 340, to: 120, dur: .10, v: .16, q: 1.2, delay: .5 }); }; O.onHit = ok => { if (S.mode === 'main') ok ? snd.note(1180, { dur: .4, v: .035, type: 'sine' }) : snd.note(240, { dur: .2, v: .03, type: 'triangle' }); };
  const cv = c.canvas; cv.tabIndex = 0; cv.setAttribute('aria-label', '3Dのりんご畑。スペースで再生・一時停止、左右の矢印で日付を動かす'); cv.addEventListener('keydown', e => { const k = e.key, d = k === 'ArrowRight' ? 1 : k === 'ArrowLeft' ? -1 : 0; if (d) { e.preventDefault(); halt(); if (S.mode === 'cut') { const r = $('rgCutR'); r.value = +r.value + d * 25; r.dispatchEvent(new Event('input', { bubbles: true })); } else if (S.mode === 'main') { M.st.run = false; M.setDay(M.st.day + d * 2); } } else if (k === ' ' || k === 'Enter') { e.preventDefault(); halt(); if (S.mode === 'cut') $('rgCutPlay').click(); else if (S.mode === 'main') M.play(); } });
  c.floor = (x, z) => S.mode === 'main' ? O.hg(x, z) + .16 : -99; c.on(tick); window.V = { S, c, M, O, get cut() { return cut; }, get gra() { return gra; }, set, halt, auto: start, setMode, hooks, MODES, view, get stg() { return stg; } };
  if (og) { ogScene(); c.start(); return; } let ready = false; const slots = [...document.querySelectorAll('.cx-slot')]; stg = stages(c, el, slots.map(e => ({ slot: e, mode: e.dataset.m })), setMode, { busy: () => !ready }); stg.onMove = () => { if (S.auto && stg.L[stg.cur].mode !== 'main') halt(); hooks.mark?.(); }; setMode('main'); P(.97); await nx(); c.start(); P(1);
  await new Promise(r => setTimeout(r, 300)); cut = new Cut(c, M); await cut.build(E); MODES.cut = cut; await nx(); gra = new Graft(c, M); await gra.build(E, O.T); MODES.graft = gra; while (S.auto) await new Promise(r => setTimeout(r, 300)); stg.poster(1); await nx(); stg.poster(2); ready = true; S.ready = 1; stg.ask();
}
// ②③のまわりの光（明るい窓のある部屋）
function studio() { const s = new THREE.Scene(), b = (w, h, p, k) => { const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ color: new THREE.Color(...k), side: 2 })); m.position.set(...p); m.lookAt(0, 0, 0); s.add(m); }; s.add(new THREE.Mesh(new THREE.SphereGeometry(20, 24, 16), new THREE.MeshBasicMaterial({ color: '#b8ad98', side: THREE.BackSide }))); b(7, 9, [-9, 6, 6], [7, 6.6, 6]); b(4, 10, [10, 4, 2], [2.4, 2.6, 3]); b(14, 5, [0, 12, 0], [2.6, 2.6, 2.6]); b(30, 30, [0, -7, 0], [.42, .30, .18]); const g = new THREE.PMREMGenerator(c.r), t = g.fromScene(s, .02, .1, 60).texture; g.dispose(); return t; }
const VW = {
  all: () => mob() ? { tgt: [.62, 1.18, 0], dist: 6.9, th: .06, ph: .07, fov: 40 } : { tgt: [1.12, 1.26, 0], dist: 6.5, th: .05, ph: .07, fov: 38 }, under: () => ({ tgt: [.02, 1.55, .0], dist: mob() ? 2.0 : 1.9, th: .30, ph: -.42, fov: 64 }), far: () => mob() ? { tgt: [.4, 2.0, -5], dist: 14, th: -.24, ph: .13, fov: 44 } : { tgt: [.8, 2.2, -5], dist: 13.5, th: -.26, ph: .14, fov: 42 },
  near: () => { const a = O.T.A[20], k = smooth(M.V[M.st.v].fall + 8, M.V[M.st.v].fall + 40, M.st.day); return { tgt: [a.p.x, a.p.y + lerp(.035, -.075, k), a.p.z + .03], dist: mob() ? 1.02 : .92, th: Math.atan2(a.p.x, Math.max(.2, a.p.z)) * .5, ph: lerp(.30, .06, k), fov: 34 }; }
};
export const view = (snap, k = 2.0) => { if (S.mode !== 'main') return; c.view(VW[S.cam](), { snap, k }); O.focus = S.cam === 'near'; }; set.cam = v => { S.cam = v; view(false); };
export function setMode(m) { const X = MODES[m], old = MODES[S.mode]; if (old && old !== X) old.leave?.(); S.mode = m; c.scene = X ? X.scene : scS; if (X) { c.sunL = X.sun; c.sunDir = X.dir; } else { c.sunL = c._sl; c.sunDir = O.sky.sun.clone(); } O.hideL = !!X || !!og; if (X) { O.lb.p.show(false); O.lb.b.show(false); } $('view3d').dataset.mode = m; hooks.mode?.(m); hud = ''; if (X) X.enter(mob()); else { O.day = -9; view(true); } }
let kf = -1; function tick(dt, t) {
  if (an) { an.t += dt; const u = clamp(an.t / an.d), e = an.e ? u * u * (3 - 2 * u) : u; an.f(lerp(an.a, an.b, e)); if (u >= 1) an = null; } const X = MODES[S.mode]; if (X) X.tick(dt, t); else { O.tick(dt, t); if (S.cam === 'near') { const v = M.V[M.st.v], k = Math.round(smooth(v.fall + 8, v.fall + 40, M.st.day) * 20); if (k !== kf) { kf = k; if (!c.user) view(false, 1.6); } } }
  const D = S.mode === 'main' ? { all: 0, far: 0, under: .0, near: .42 }[S.cam] : 0; c.o.dof = damp(c.o.dof || 0, reduced() ? 0 : D, 4, dt); if (c.o.dof < .01) c.o.dof = 0; c.focus = c.c0.dist; const g = c.c1_; if (S.mode !== 'main') { g.th = clamp(g.th, -.9, .9); g.ph = clamp(g.ph, -.12, .7); } else if (S.cam !== 'under') g.ph = clamp(g.ph, -.1, 1.1);
  const on = S.mode === 'main' ? 1 : 0, d = M.st.day; snd.vol('wind', on * (d < 80 || d > 320 ? .10 : .05)); snd.vol('bee', on * Math.min(1, O.bees.length / 7) * (S.cam === 'near' ? .10 : .045)); hud_();
}
const hd = N => document.querySelectorAll('#kHud small').forEach((e, i) => e.textContent = N[i]);
function hud_() { const X = MODES[S.mode]; if (X) { if (hud !== S.mode) { hud = S.mode; hd(X.hud); } hooks.hud?.(...X.vals()); return; } if (hud !== 'main') { hud = 'main'; hd(['きょう（平年）', 'いまの木', '実の横径']); } const s = M.st, d = s.day, v = M.V[s.v], g = M.stageAt(d), al = d >= v.fall && M.compat(s.v, s.pol) && M.FR.some(f => d < f.rm && d < f.hv); hooks.hud?.(M.dateJ(d), g.e + ' ' + g.n, al ? (d < v.size[0][0] ? '約' : '') + M.diamNow(d).toFixed(1) + 'cm' : '—'); hooks.spd?.(s.run ? '⏩ ' + M.spdText() : ''); hooks.ask?.(s.run || S.auto ? '' : s.waitPol ? 'pol' : s.waitThin ? 'thin' : ''); }
// ── 通しで見る：春から冬まで→断面→ふやし方。記録や、えらんだ品種は、終わったら元にもどす
let sv = null; const run = (a, b, d, f, e = 0) => { an = { a, b, d, f, e, t: 0 }; }, D = (a, b, s) => { M.st.day = a; M.prev(a); run(a, b, s, x => { M.st.day = Math.min(364.9, x); M.touch(); }); }, main = v => { if (S.mode !== 'main') setMode('main'); S.cam = v; view(false, 1.6); hooks.mark?.(); }, F = () => M.V.fuji;
const TR = tour(S, hooks, [
  { s: 5.0, a: '① 雪の中で、春を待つ', b: '1月から3月は、枝を切る「せん定」の季節です', f: () => { S.auto = true; const s = M.st; Object.assign(s, { run: false, v: 'fuji', pol: 'tsugaru', thin: 'std', waitPol: false, waitThin: false }); M.buildFruits(); setMode('main'); S.cam = 'far'; view(true); D(12, 70, 5); O.season(12, 1, true); at(1.6, () => main('all')); } },
  { s: 6.5, a: '② 芽が出て、葉が開く', b: '4月。葉が光合成をはじめます', f: () => { main('near'); D(90, F().bloom - 7, 6.5); } },
  { s: 8.5, a: '③ 花が咲いて、ハチが花粉をはこぶ', b: 'りんごは、ちがう品種の花粉がいります', f: () => { D(F().bloom - 7, F().full + 1.5, 6); } },
  { s: 6.5, a: '④ 花びらが散って、小さな実がつく', b: 'つけ根がふくらみはじめます', f: () => { main('all'); D(F().full + 1.5, F().thinA - 1, 6.5); } },
  { s: 7.0, a: '⑤ 摘果', b: 'よい実を残して、ほかを取ります', f: () => { main('near'); D(F().thinA - 1, F().thinC + 4, 7); } },
  { s: 6.5, a: '⑥ 実がふくらむ', b: '葉で作った糖が、実に運ばれます', f: () => { D(F().thinC + 4, F().color, 6.5); } },
  { s: 6.5, a: '⑦ 色づく', b: '日光が当たると、赤くなります', f: () => { D(F().color, F().harvest - .5, 6); at(3.4, () => main('all')); } },
  { s: 6.5, a: '⑧ 収穫', b: 'ふじは、11月上旬ごろ。1つずつ手でもぎとります', f: () => { D(F().harvest - .5, F().harvest + 5, 6); } },
  { s: 6.5, a: '⑨ 葉が落ちて、また冬へ', b: '来年の花の芽は、もうできています', f: () => { main('far'); D(F().harvest + 5, 356, 6.5); } },
  { s: 10.5, a: '⑩ 食べているのは、花のどこ？', b: '花のつけ根がふくらんで、実になりました', f: () => { setMode('cut'); const s = M.st; s.cutRun = false; s.cutCol = true; s.cutX = false; run(0, 1, 7.4, x => { s.cut = x; }); } },
  { s: 9.5, a: '⑪ ふじの種をまくと…', b: '親とはちがう、りんごになります', f: () => { setMode('graft'); const s = M.st; s.gRun = false; s.g = 'seed'; run(0, 1, 7.6, x => { s.gt = x; }); } },
  { s: 10.0, a: '⑫ 接ぎ木をすると…', b: 'ふじのまま、ふやせます', f: () => { const s = M.st; s.g = 'graft'; gra.vk = ''; run(0, 1, 8.2, x => { s.gt = x; }); } }
], () => fin()); let tm = []; const at = (s, f) => tm.push(setTimeout(() => { if (S.auto) f(); }, s * 1000));
const fin = () => { an = null; tm.forEach(clearTimeout); tm = []; if (sv) { const s = sv; sv = null; S.cam = s.cam; Object.assign(M.st, s.st); M.buildFruits(); M.prev(M.st.day); O.fly.length = O.bees.length = 0; M.touch(); hooks.gb?.(); } setMode(stg ? stg.L[stg.cur].mode : 'main'); O.season(M.st.day, 1, true); hooks.tourEnd?.(); };
export const start = () => { if (!MODES.graft) { hooks.say?.('じゅんびしています', 'もう少し待ってから、おしてください', 2.5); S.auto = false; return; } if (stg && stg.L[stg.cur].mode !== 'main') stg.move(0); sv = { cam: S.cam, st: { ...M.st, run: false } }; TR.start(); }; export { start as auto };
export const halt = () => { if (TR.stop()) { fin(); hooks.mark?.(); return true; } };
function ogScene() { const v = M.V.fuji; M.st.day = v.harvest - 3; M.prev(M.st.day); setMode('main'); O.season(M.st.day, 1, true); const a = O.T.A[20].p; void a; c.view({ tgt: [.25, 1.42, .2], dist: 3.5, th: -.20, ph: .02, fov: 40 }, { snap: true }); }
void V3;
