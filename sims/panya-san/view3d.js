// パン屋さん：主役の3D（パン・場面・手順）
import { Cine, THREE, V3, clamp, lerp, damp, ease, reduced, smooth } from '../../assets/cine/core.js';
import { Snd } from '../../assets/cine/sound.js';
import * as B from './bread.js';
import * as H from './heat.js';
import { Stage } from './stage.js';
window.__err = []; addEventListener('error', e => window.__err.push(e.message)); addEventListener('unhandledrejection', e => { if (e.reason !== STOP) window.__err.push('p:' + (e.reason?.message || e.reason)); });
const $ = s => document.querySelector(s), el = $('#view3d'), Q = new URLSearchParams(location.search), mob = matchMedia('(max-width:640px)').matches, STOP = 'stop';
export const INFO = {
  french: { n: 'フランスパン', e: '🥖', W: .45, gl: .20, wash: .10, act: 'cut' }, kuro: { n: 'クロワッサン', e: '🥐', W: .60, gl: .85, wash: .9, act: 'egg' }, shoku: { n: '山型食パン', e: '🍞', W: .64, gl: .55, wash: .7, act: 'egg' },
  melon: { n: 'メロンパン', e: '🍈', W: .86, gl: .10, wash: .05, act: 'sugar' }, an: { n: 'あんパン', e: '🫘', W: .80, gl: .95, wash: .95, act: 'egg' }, campa: { n: 'カンパーニュ', e: '🌾', W: 1.16, gl: .08, wash: .03, act: 'cut' },
};
export const IDS = Object.keys(INFO);
export const c = window.c = new Cine(el, { fov: 27, near: .4, far: 90, look: 'day', exposure: 1, bloom: .42, threshold: 1.5, ao: .85, aoR: .4, aoFar: 30, dof: .34, grain: .010, shadow: 2048, minDist: 2.4, maxDist: 22, minPh: .04, maxPh: 1.25, wide: 1.5, squeeze: .30 });
export const st = new Stage(c, mob), snd = new Snd($('#pySnd')); snd.bed('fire', { f: 260, q: .5, v: 0, lfo: 1.3, type: 'lowpass' });

// ── パン1こ
const GEO = new Map(), geo = (id, lod) => { const k = id + lod; if (!GEO.has(k)) { const hi = mob || c.q < 2 ? [id === 'french' ? 170 : 150, id === 'french' ? 210 : 140] : [id === 'french' ? 230 : 200, id === 'french' ? 290 : 180], md = mob ? [80, 76] : [120, 110]; const [a, b] = lod === 'hi' ? hi : lod === 'md' ? md : [44, 36]; GEO.set(k, B.build(id, a, b)); } return GEO.get(k); };
const MATS = new Map();
export class Loaf {
  constructor(id, lod = 'hi') {
    this.id = id; const G = this.G = geo(id, lod), m = this.mat = B.breadMat(c.r, id), D = B.depthMat(m), cm = this.cm = B.crumbMat(c.r, id, m), g = this.g = new THREE.Group(); this.U = m.userData.U; this.K = cm.userData.U.uK.value; const add = (q, mt, p, dep) => { const o = new THREE.Mesh(q, mt); o.castShadow = o.receiveShadow = true; if (dep) o.customDepthMaterial = D; p.add(o); return o; };
    this.L = new THREE.Group(); this.R = new THREE.Group(); g.add(this.L, this.R); add(G.L, m, this.L, 1); add(G.R, m, this.R, 1); this.caps = [add(G.cap, cm, this.L), add(G.cap, cm, this.R)]; this.caps.forEach(o => o.visible = false); this.s = { shape: 1, rise: 1, w: 1, brown: .6, coat: 1, score: 1, core: 100, crust: 3 };
    if (id === 'an') this._seeds(); this.apply();
  }
  _seeds() { const { P, nu, nv } = this.G, A = [[], []], R = B.n3; for (let j = 1; j < nv; j++) for (let i = 0; i < nu; i++) { const n = j * (nu + 1) + i, x = P[2][n * 3], y = P[2][n * 3 + 1], z = P[2][n * 3 + 2], d = Math.hypot(x, z); if (y > .5 && d < .20 && (R(i * 7.3, j * 3.1, 1) * .5 + .5) * (1.15 - d * 2) > (nu > 150 ? .70 : .60)) A[x < 0 ? 0 : 1].push(n); }
    const g = new THREE.SphereGeometry(.017, 8, 6).scale(1, .5, .68), m = new THREE.MeshStandardMaterial({ color: '#d8b98a', roughness: .5 }); this.sd = A.map((a, k) => { const o = new THREE.InstancedMesh(g, m, a.length); o.castShadow = false; o.receiveShadow = true; o.frustumCulled = false; o.userData.a = a; (k ? this.R : this.L).add(o); return o; }); }
  // 見た目を反映
  apply() {
    const s = this.s, I = INFO[this.id], U = this.U; U.uM.value.set(s.shape, s.rise, s.sink || 0, s.w); U.uB.value.set(s.brown, lerp(.10, lerp(I.wash, I.gl, smooth(.05, .4, s.brown)), s.coat) * (1 - .5 * smooth(1, 1.4, s.brown)), smooth(.3, .9, s.shape) * (s.dust ?? 1), s.heat || 0); U.uC.value.set(s.score, 1); this.K.set(clamp(s.crust, .4, 9) / 100, 1 - smooth(84, 95, s.core), 0);
    if (this.sd) { const [P0, P1, P2] = this.G.P, o = this._o ||= new THREE.Object3D(); for (const m of this.sd) { m.visible = s.shape > .9; m.userData.a.forEach((n, i) => { const v = [0, 1, 2].map(e => lerp(P1[n * 3 + e], P2[n * 3 + e], s.rise)); o.position.set(v[0], v[1] + .008, v[2]); o.rotation.set(.1, n * 1.7, 0); o.scale.setScalar(.8 + (n % 5) * .1); o.updateMatrix(); m.setMatrixAt(i, o.matrix); }); m.instanceMatrix.needsUpdate = true; } }
    return this;
  }
  set(o) { Object.assign(this.s, o); return this.apply(); }
  // 焼いた結果を反映（t分）
  baked(sim, t) { const r = sim.V0; this.sim = sim; return this.set({ shape: 1, w: 1, score: 1, coat: 1, rise: clamp(H.at(sim.up, t) / r, 0, 1.05), brown: H.at(sim.br, t), core: H.at(sim.tc, t), crust: H.at(sim.cr, t) }); }
  // 切って開く k=0〜1
  open(k) { const on = k > 0, a = INFO[this.id].W * .90 + (this.id === 'kuro' ? .30 : .08), th = 1.12; this.caps.forEach(o => o.visible = on); this.L.position.set(-a * k, 0, .25 * k); this.R.position.set(a * k, 0, .25 * k); this.L.rotation.y = -th * k; this.R.rotation.y = th * k; this.k = k; return this; }
  free() { this.mat.dispose(); this.cm.dispose(); this.g.removeFromParent(); }
}
// ── 計算（同じ条件は使い回す）
const SM = new Map(); export const sim = (id, T, s) => { const k = `${id}|${T}|${+s}`; if (!SM.has(k)) { const o = H.bake(id, T, !!s), r = H.REC[id]; o.V0 = T === r.T && +s === r.st ? H.at(o.up, r.t) : sim(id, r.T, r.st).V0; if (SM.size > 60) SM.clear(); SM.set(k, o); } return SM.get(k); };

// ── 状態
export const S = { id: Q.get('b') in INFO ? Q.get('b') : 'kuro', T: 200, t: 16, st: 0, mode: 'show', cut: 0 }; { const r = H.REC[S.id]; S.T = r.T; S.t = r.t; S.st = r.st; }
let main = null; const side = {}, SLOT = { shoku: [-2.55, -1.75, .42], campa: [.15, -2.35, .3], french: [2.55, -2.15, -.16], melon: [-1.05, -1.55, .2], an: [1.32, -1.35, 0], kuro: [-.75, -2.9, -.2] };
const boardY = .17; export const hooks = {};
function place() { const oven = st.k === 'oven'; main.g.position.set(0, oven ? .0 : st.board.visible ? boardY : 0, oven ? .4 : .1); }
export function pick(id) { S.id = id; const r = H.REC[id]; Object.assign(S, { T: r.T, t: r.t, st: r.st, cut: 0 }); main?.free(); main = new Loaf(id); c.scene.add(main.g); main.g.rotation.y = { french: .30, kuro: .0, shoku: .42, melon: .25, an: 0, campa: .35 }[id]; for (const k in side) side[k].g.visible = k !== id; refresh(); place(); }
export const refresh = () => { main.baked(sim(S.id, S.T, S.st), S.t); hooks.data?.(); };

// ── カメラ
const fit = (w, h) => { const k = Math.tan(c.cam.fov * Math.PI / 360); return Math.max(w / 2 / (k * c.cam.aspect), h / 2 / k); };
const VW = {
  show: () => ({ tgt: [0, mob ? .55 : .72, -.45], dist: fit(mob ? 4.4 : 7.0, 3.4), th: -.10, ph: .30 }), near: () => { const l = B.LEN[S.id]; return { tgt: [0, mob ? .10 : S.id === 'shoku' ? .46 : .30, .1], dist: fit(l * (mob ? 1.86 : 2) + (mob ? .35 : 1.1), 2.5), th: mob ? .30 : .12, ph: mob ? .60 : .42 }; },
  dough: () => ({ tgt: [0, mob ? .05 : .20, 0], dist: fit(mob ? 3.6 : 4.7, 3.1), th: .16, ph: mob ? .58 : .36 }), oven: () => ({ tgt: [-.12, mob ? .78 : .42, -.6], dist: fit(mob ? 3.9 : 4.6, 3.9) + .6, th: .10, ph: .17 }), cut: () => { const w = INFO[S.id].W; return { tgt: [0, .45, .3], dist: fit(w * 4 + 1.0, 2.2), th: 0, ph: .34 }; },
  row: () => ({ tgt: [0, .3, mob ? .2 : 0], dist: fit(rowW + .8, 3), th: 0, ph: mob ? .62 : .46 }),
};
let vk = 'show', rowW = 8; export const view = (k, o = {}) => { vk = k; c.view(VW[k](), { k: 2.4, ...o }); }; c.onResize = () => view(vk, { snap: true });
new ResizeObserver(() => { clearTimeout(view.t); view.t = setTimeout(() => { if (!c.user) view(vk); }, 160); }).observe(el);

// ── 手順を進める部品（途中で止められる）
let tok = 0, live = []; const chk = r => { if (r !== tok) throw STOP; };
export function halt() { tok++; for (const s of live) s(); live = []; st.peel.visible = st.knife.visible = st.lame.visible = st.brush.visible = st.tin.visible = false; st.uSt.k.value = 0; c.fade = 0; rowClear(); snd.vol('fire', 0); hooks.hud?.(null); hooks.bar?.(0); }
const T = async (d, f, e = ease.io) => { const r = tok, s = c.tween(d, k => { if (r === tok) f(k); }, { e }); live.push(s); await s.done; chk(r); }, W = d => T(d, () => { }), say = (a, b = '', d) => hooks.say?.(a, b, d);
async function scene(k, f) { await T(.42, x => c.fade = x, ease.in); st.mood(k); f?.(); c.calm(3); await T(.05, () => { }); await T(.6, x => c.fade = 1 - x, ease.out); }
const steam = (k, y = .5, sx = 1, sz = .4) => { st.uSt.k.value = k; st.uSt.sz.value.set(sx, y, sz); };
const crackle = async (n = 16) => { for (let i = 0; i < n; i++) snd.hit({ f: 2600 + Math.random() * 3800, q: 5, dur: .035, v: .10 + Math.random() * .12, delay: Math.pow(Math.random(), 1.3) * 3.4 }); };
const shopUI = on => { st.board.visible = on; for (const k in side) side[k].g.visible = on && k !== S.id; st.fk.value = on ? .62 : 1.25; st.cloth.visible = on; st.wheat.visible = on; place(); };

// ── 作るところを見る
export async function make() {
  halt(); const r = ++tok, I = INFO[S.id], R = H.REC[S.id]; Object.assign(S, { T: R.T, t: R.t, st: R.st, cut: 0, mode: 'make' }); c.user = 0; hooks.mode?.(); hooks.data?.();
  try {
    await T(.4, k => c.fade = k, ease.in); st.mood('night'); main.open(0); main.set({ shape: 0, rise: 0, w: .74, brown: 0, coat: 0, score: 0, core: 28, crust: .5 }); shopUI(false); view('dough', { snap: true }); await T(.7, k => c.fade = 1 - k, ease.out);
    say('まだ暗い朝、生地をふくらませる', '酵母が糖を食べて、ガスを出します'); hooks.bar?.(.05); hooks.clock?.(4, 0);
    await T(4.2, k => { main.set({ w: lerp(.74, 1.04, k) + .008 * Math.sin(k * 26) * (1 - k) }); hooks.clock?.(4 + k * 1.1); }, ease.lin); hooks.bar?.(.2);
    say(S.id === 'shoku' ? '3つに丸めて、型に入れる' : S.id === 'kuro' ? 'のばして、くるくる巻く' : S.id === 'an' ? 'あんを包んで、丸める' : S.id === 'melon' ? 'クッキー生地をかぶせる' : '形を作る', S.id === 'kuro' ? 'バターをはさんだ生地。巻くと層が重なります' : S.id === 'melon' ? '上のしま模様は、クッキー生地につけます' : 'ガスを残すように、やさしくさわります');
    snd.hit({ f: 260, q: .8, dur: .3, v: .4 }); st.puff(0, .1, .1, 2.0); await T(1.7, k => { main.set({ shape: k, w: lerp(1.04, .96, k) }); }); if (S.id === 'shoku') { st.tin.visible = true; st.tin.rotation.y = main.g.rotation.y; await T(1.0, k => { st.tin.position.set(0, lerp(0, 0, k), .1); st.tin.scale.setScalar(lerp(.02, 1, k)); }, ease.out); } hooks.clock?.(5, 30); await W(1.0); hooks.bar?.(.34);
    hooks.clock?.(5, 45); await deco(I); hooks.bar?.(.46);
    // かまへ
    say(''); await scene('oven', () => { main.g.position.set(0, .08, 8.5); st.peel.visible = true; st.peel.position.set(0, .055, 8.5); if (S.id === 'shoku') st.tin.position.set(0, .08, 8.5); view('oven', { snap: true }); snd.vol('fire', .22); hooks.clock?.(6, 0); }); say('石がまへ', `${R.T}℃。火のそばで、上下からじっくり`);
    await T(1.7, k => { const z = lerp(8.5, .4, k); main.g.position.z = st.peel.position.z = z; if (S.id === 'shoku') st.tin.position.z = z; }, ease.out); await T(.9, k => { st.peel.position.z = lerp(.4, 11, k); main.g.position.y = lerp(.08, 0, k); if (S.id === 'shoku') st.tin.position.y = main.g.position.y; }, ease.in); st.peel.visible = false;
    if (R.st) { say('蒸気を入れる', '皮がすぐにかわかず、よくのびます'); snd.hit({ f: 5200, q: .5, dur: 1.6, v: .3 }); steam(1.5, .1, 2.2, 1.2); await W(1.3); }
    await run(R.t, 9.5, .5, .82, t => hooks.clock?.(6, 5 + t));
    // とり出す
    say(''); await scene('day', () => { snd.vol('fire', 0); hooks.hud?.(null); main.set({ heat: 0 }); st.tin.visible = false; shopUI(true); view('near', { snap: true }); steam(1, .55, B.LEN[S.id] * .6, .3); }); hooks.clock?.(6, 10 + R.t); crackle(26); hooks.bar?.(.86); say('焼きあがり！', '外の皮が冷えて、パチパチ鳴ることがあります'); await W(3.2);
    await slice(); hooks.bar?.(1); say(`${I.n}の中`, CUTTXT[S.id]); st.uSt.k.value = .4; S.mode = 'show'; hooks.mode?.(); hooks.bar?.(0);
  } catch (e) { if (e !== STOP) throw e; }
}
const CUTTXT = { french: '大きさのちがう穴が、たくさんあいています', kuro: 'うずまきの層。間にすきまがあります', shoku: '細かい穴が、すきまなくならんでいます', melon: '外はクッキー、中はふわふわ', an: 'あんの上に、すきまができます', campa: '穴は中くらい。皮が厚めです' };
// 仕上げのひと手間：切れ目・卵・砂糖
async function deco(I) {
  const g = main.g, L = B.LEN[S.id], y = 1.0; if (I.act === 'cut') {
    const CT = B.CUTS[S.id]; say('刃で、切れ目を入れる', 'ふくらむ場所を、先に決めておきます'); view('near'); await W(.5); const m = st.lame; m.visible = true; g.add(m); const n = CT.length; for (let i = 0; i < n; i++) { snd.hit({ f: 3200, q: 1.2, dur: .22, v: .14, delay: .08 }); const [xk, , th, l] = CT[i]; await T(n > 3 ? .52 : .95, k => { const al = lerp(-l, l, k), x = xk + al * Math.cos(th), z = al * Math.sin(th), h = S.id === 'french' ? .46 : .82; m.position.set(x, h - .30 * (z * z) - .05 + .25 * Math.pow(Math.abs(k * 2 - 1), 8), z * .9); m.rotation.set(-.25, -th, .28); main.set({ score: (i + k) / n }); }, ease.io); } m.visible = false; c.scene.add(m); main.set({ score: 1.01 }); await W(.5);
  } else if (I.act === 'egg') {
    say('卵をぬる', 'つやと、きれいな焼き色のために'); view('near'); await W(.4); const b = st.brush; b.visible = true; const f = S.id === 'shoku' ? .92 : S.id === 'an' ? .55 : .72; for (let i = 0; i < 3; i++) { snd.hit({ f: 1500, q: .6, dur: .5, v: .08 }); await T(.75, k => { const x = lerp(-L * .8, L * .8, i % 2 ? 1 - k : k), q = x / L; b.position.set(x, f * Math.sqrt(Math.max(.1, 1 - q * q * (S.id === 'shoku' ? .1 : .75))), .1 + (i - 1) * .22); b.rotation.set(.3, 0, i % 2 ? -.35 : .35); main.set({ coat: (i + k) / 3 }); }); } b.visible = false; await W(.3);
  } else { say('砂糖をまぶす', '焼くと、さくっとした皮になります'); view('near'); snd.hit({ f: 6000, q: .8, dur: .8, v: .12 }); st.puff(0, .7, .1, 1.6); await T(1.5, k => main.set({ coat: k })); }
}
// 焼く：0分→min分。sec秒で見せる
let baking = 0; async function run(min, sec, b0 = 0, b1 = 1, ck) {
  const s = sim(S.id, S.T, S.st), seen = {}; steam(S.st ? 1.2 : 0, .1, 2.2, 1.2); const EV = [['a', () => 1, 'まず、表面があたたまる', ''], ['b', t => H.at(s.tc, t) > 35 || t > min * .3, '大きくふくらむ', '中の温度が35〜70℃のあいだに、ぐんとのびます'], ['c', t => H.at(s.tc, t) > 65, '酵母が、働きを終える', '60〜70℃で死んで、ガスはもう出ません'], ['d', t => H.at(s.tc, t) > 77, 'でんぷんが固まり始める', '76℃くらいから。パンの骨組みができます'], ['e', t => H.at(s.ts, t) > 112, '皮だけが、茶色くなる', '105℃をこえた皮で、色と香りが生まれます']];
  await T(sec, k => { const t = k * min; S.t = t; main.baked(s, t); main.set({ heat: .5 * smooth(0, .3, k) }); st.uSt.k.value = S.st ? 1.2 * smooth(6, 2, t) : .12; for (const [i, f, a, b] of EV) if (!seen[i] && f(t)) { if (Object.keys(seen).every(q => seen[q] < t - min * 1.25 / sec) || i === 'a') { seen[i] = t; say(a, b); } } hooks.hud?.(t, s); ck?.(t); hooks.data?.(true); hooks.bar?.(lerp(b0, b1, k)); }, ease.lin);
}
// 包丁で切って、ひらく
export async function slice() {
  c.user = 0; view('cut'); const n = st.knife, top = main.G.cy * 2 + .3; n.visible = true; const by = main.g.position.y, ry = main.g.rotation.y; say('切ってみる', ''); await T(.5, k => { main.g.rotation.y = lerp(ry, 0, k); n.position.set(0, by + top + .9 * (1 - k), 1.6); n.rotation.set(0, Math.PI / 2, 0); }); n.position.z = 1.9;
  let last = 0; await T(1.9, k => { const w = Math.sin(k * 21); n.position.set(0, by + lerp(top, .02, k), 1.9 + .42 * w); if (Math.floor(k * 7) !== last) { last = Math.floor(k * 7); snd.hit({ f: 1900 + 500 * (last % 2), q: .7, dur: .2, v: .16 }); } }, ease.lin); n.visible = false; S.cut = 1; hooks.mode?.(); await T(1.1, k => main.open(k)); 
}
export async function cutNow() { halt(); ++tok; if (S.mode === 'row') S.mode = 'show'; main.open(0); refresh(); try { if (st.k !== 'day') { st.mood('day'); } shopUI(true); await slice(); say(`${INFO[S.id].n}の中`, H.at(sim(S.id, S.T, S.st).tc, S.t) < 90 ? '中が、まだ生です。もう少し焼きましょう' : CUTTXT[S.id]); hooks.mode?.(); } catch (e) { if (e !== STOP) throw e; } }
export function reset(v = 'show') { halt(); S.mode = 'show'; S.cut = 0; c.user = 0; st.mood('day'); main.open(0); main.set({ heat: 0 }); main.g.visible = true; main.g.rotation.y = { french: .30, kuro: 0, shoku: .42, melon: .25, an: 0, campa: .35 }[S.id]; shopUI(true); refresh(); steam(.30, .55, B.LEN[S.id] * .6, .3); view(v); say(''); hooks.mode?.(); }

// ── 自分で焼く
export async function mine() {
  halt(); ++tok; S.mode = 'mine'; S.cut = 0; c.user = 0; hooks.mode?.(); say(''); try {
    await T(.4, k => c.fade = k, ease.in); st.mood('oven'); main.open(0); main.g.visible = true; main.set({ shape: 1, rise: 0, w: 1, brown: 0, coat: 1, score: 1, core: 28, crust: .5, heat: 0 }); shopUI(false); main.g.position.set(0, .08, 8.5); st.peel.visible = true; view('oven', { snap: true }); snd.vol('fire', .22); T(.6, x => c.fade = 1 - x, ease.out).catch(() => { }); if (S.id === 'shoku') { st.tin.visible = true; st.tin.scale.setScalar(1); st.tin.rotation.y = main.g.rotation.y; st.tin.position.set(0, .08, 8.5); }
    await T(1.5, k => { const z = lerp(8.5, .4, k); main.g.position.z = st.peel.position.z = z; st.tin.position.z = z; }, ease.out); await T(.7, k => { st.peel.position.z = lerp(.4, 11, k); main.g.position.y = st.tin.position.y = lerp(.08, 0, k); }, ease.in); st.peel.visible = false; if (S.st) { snd.hit({ f: 5200, q: .5, dur: 1.6, v: .3 }); } S.baking = 1; hooks.mode?.(); await run(60, 30, 0, 1); await out();
  } catch (e) { if (e !== STOP) throw e; }
}
export async function out() {
  const t = S.t; for (const s of live) s(); live = []; tok++; S.baking = 0; S.t = Math.round(t * 2) / 2; try { await scene('day', () => { snd.vol('fire', 0); hooks.hud?.(null); st.tin.visible = false; shopUI(true); refresh(); main.set({ heat: 0 }); view('near', { snap: true }); steam(1, .55, B.LEN[S.id] * .6, .3); }); crackle(20); S.mode = 'result'; hooks.bar?.(0); const v = verdict(); say(v.a, v.b); v.ok ? snd.good() : snd.bad(); hooks.mode?.(); } catch (e) { if (e !== STOP) throw e; }
}
export function verdict() { const s = sim(S.id, S.T, S.st), g = H.GOAL[S.id], b = H.at(s.br, S.t), k = H.at(s.tc, S.t), v = H.at(s.up, S.t) / s.V0, w = `${S.T}℃で${S.t % 1 ? S.t.toFixed(1) : S.t}分`;
  if (k < 80) return { a: 'まだ生地のまま', b: `${w}。中は${k.toFixed(0)}℃で、固まっていません` }; if (b > 1.02) return { a: k < 93 ? '外はこげて、中は生' : 'こげてしまった', b: `${w}。皮が${H.at(s.ts, S.t).toFixed(0)}℃まで上がりました` }; if (k < 93) return { a: '中が、もう少し', b: `${w}。中は${k.toFixed(0)}℃。95℃くらいまで焼きたい` }; if (b < g * .45) return { a: '火は通ったけれど、白い', b: `${w}。皮が${H.at(s.ts, S.t).toFixed(0)}℃で、色がつきにくい` }; if (b < g * .8) return { a: 'うすい、きつね色', b: `${w}。やわらかめの焼き上がり` }; if (b < g * 1.28) return { a: 'こんがり、みごとな焼き色！', b: `${w}。${v < .95 ? '蒸気があると、もっとふくらみます' : 'お店に出せます'}`, ok: 1 }; return { a: 'しっかり、こい焼き色', b: `${w}。皮が厚く、香ばしい焼き上がり`, ok: 1 }; }

// ── 焼き時間でくらべる
let ROW = [], LB = []; function rowClear() { ROW.forEach(l => l.free()); ROW = []; LB.forEach(l => { l.on = false; l.d.remove(); const i = c.lbs.indexOf(l); if (i >= 0) c.lbs.splice(i, 1); }); LB = []; if (main) main.g.visible = true; }
export function row() {
  halt(); ++tok; S.mode = 'row'; S.cut = 0; c.user = 0; st.mood('day'); shopUI(false); st.fk.value = .5; main.open(0); main.g.visible = false; const id = S.id, R = H.REC[id], ks = [.45, .72, 1, 1.4, 1.9], turn = { french: 1.35, kuro: 1.57, shoku: 1.42 }[id], sp = { french: 1.28, kuro: 1.62, shoku: 1.72, melon: 1.98, an: 1.86, campa: 2.6 }[id], s = sim(id, S.T, S.st);
  ks.forEach((k, i) => { const l = new Loaf(id, 'md'), t = Math.min(60, Math.round(R.t * k)); l.baked(s, t); let x = (i - 2) * sp, z = 0; if (mob) { const dp = { french: 4.1, kuro: 2.3, shoku: 2.7 }[id] || sp * 1.02; x = i < 3 ? (i - 1) * sp : (i - 3.5) * sp; z = i < 3 ? -dp * .5 : dp * .5; } l.g.position.set(x, .0, z); l.g.rotation.y = turn ?? .2; c.scene.add(l.g); ROW.push(l); LB.push(c.label(`${t}分`, V3(x, main.G.cy * 2 + .22, z), { cls: 'py-t' + (k === 1 ? ' key' : '') })); });
  rowW = sp * (mob ? 2 : 4) + ({ french: mob ? 1.0 : 2.3, kuro: 1.7, shoku: 1.5 }[id] || sp); view('row'); steam(0); say(`${S.T}℃で焼く時間をくらべる`, ''); hooks.mode?.();
}

// ── はじめる
export async function boot() {
  const t0 = performance.now(); for (const id of IDS) { const l = new Loaf(id, 'md'); l.baked(sim(id, H.REC[id].T, H.REC[id].st), H.REC[id].t); const [x, z, r] = SLOT[id]; l.g.position.set(x, 0, z); l.g.rotation.y = r; side[id] = l; st.shop.add(l.g); }
  st.shelves(id => geo(id, 'lo').all, id => { const m = B.breadMat(c.r, id), k = m.userData.U; k.uB.value.set(H.GOAL[id], INFO[id].gl, 1, 0); return m; });
  pick(S.id); reset(); view('show', { snap: true }); st.fk.value = .62; c.on((dt, t) => st.step(dt, t)); c.on(() => { c.focus = (c._fv ||= V3()).copy(c.c0.tgt); c.focus.y = .4; c.focus.z += .25; }); c.start(); window.__boot = performance.now() - t0;
  if (Q.get('og')) el.classList.add('og');
}
c.canvas.addEventListener('pointermove', e => { if (c.held) c.user = 1; });
export const Lmain = () => main; window.P = { side, S, make, mine, out, row, reset, cutNow, pick, view, st, c, H, sim, halt, refresh, Lmain, VW };
