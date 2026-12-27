// ブラックホールに近づく・落ちる 3D：景色は hole.js（光の道すじを計算）、数字は sim.js
import { THREE, Cine, V3, clamp, lerp, damp } from '../../assets/cine/core.js';
import { useMats, mesh } from '../../assets/cine/mats.js';
import { Snd } from '../../assets/cine/sound.js';
import { tour, qs } from '../../assets/cine/kit.js';
import { Hole } from './hole.js';
import { shipModel, astronaut } from './craft.js';
import { st, PRE, dil, tideG, xSpag, stretchOf, fallStart, fallStep, fmtX, f3, jp, bai, bhName, LIMIT_G } from './sim.js';
const PI = Math.PI, sm = x => { x = clamp(x); return x * x * (3 - 2 * x); }, x2k = x => Math.log(x) / Math.log(1000) * 1000;
export const S = { tab: 'ship', pre: 'sgr', m: 6.6, k: x2k(10), h: 150, jump: '', cam: 'hole', auto: false }, hooks = {};
export let c, snd, H, fall = null, clockF = 0, clockS = 0; let ship, man, lightW, lightC, xg = null, xs = 10, look = 0, lookT = 0, yaw = 0, arrows = [], lbl = [], T = 0, og = qs.get('og'), done = 0, warp = 0, shk = 0, lastX = 10;
const a0 = V3(), a1 = V3(), q0 = new THREE.Quaternion(), UP = V3(0, 1, 0);
export const x = () => st.x;
// 画面の広さ（遠い時はズーム、近い時は広く）
const fovOf = x => { const P = [[1, 104], [1.5, 100], [3, 88], [6, 66], [10, 52], [30, 27], [100, 13], [1001, 5]]; let i = 1; while (i < P.length - 1 && P[i][0] < x) i++; const [a, b] = [P[i - 1], P[i]], k = clamp((Math.log(x) - Math.log(a[0])) / (Math.log(b[0]) - Math.log(a[0]))); return lerp(a[1], b[1], k); };
export const zoomOf = () => 52 / H.fov;
const cam = (C, T, fov) => { a0.set(C[0] - T[0], C[1] - T[1], C[2] - T[2]); const d = a0.length(); return { tgt: T, dist: d, th: Math.atan2(a0.x, a0.z), ph: Math.asin(a0.y / d), fov }; };
// ブラックホールは -up の方（おくの少し下）にある。画面の中で少し上に見えるように、見る所をずらす
export const VIEW = {
  ship: () => cam([3.0, 1.5, 14.2], [1.35, 1.2, 0], 40), body: () => { const k = Math.max(1, man?.kt || 1), d = 2.5 + k * .95; return cam([.62, .30 * d * .4, d], [.40, .06, 0], 40); }, fall: () => cam([.35, 1.0, 2.9], [.12, .28, -.4], 48),
  out: () => cam([-2.4, .5, -9.6], [0, .5, 0], 44),
};
const vn = () => S.cam === 'out' && S.tab !== 'fall' ? 'out' : S.tab === 'ship' ? 'ship' : S.tab;
let lastV = ''; const setCam = snap => c.view(VIEW[vn()](), { snap, k: 2.2 });
export async function boot() {
  const L = p => hooks.load?.(p), nx = () => new Promise(r => setTimeout(r, 0)); c = new Cine(document.getElementById('view3d'), { fov: 40, look: 'night', bloom: .62, threshold: 1.0, near: .05, far: 400, ao: 0, dof: 0, minDist: 1.2, maxDist: 26, minPh: -1.2, maxPh: 1.3, wide: 1.5, squeeze: .85, shadow: 1024, exposure: 1.05, grain: .012 }); useMats(c); L(.1); await nx();
  c.env([0x1a2238, 0x4a2c18, 0x100c10], .55); H = new Hole(c, { inc: .155 }); H.inset(); H.M.uniforms.stg.value = 1.25; L(.35); await nx(); lightW = c.sun(V3(-.55, .35, -.9), 0xffb070, 3.6, 7, V3(0, 0, 0)); { const l = lightC = new THREE.DirectionalLight(0x9fc0ff, 1.15); l.position.set(5, 7, 6); c.scene.add(l, l.target); const f = new THREE.DirectionalLight(0xffc890, .8); f.position.set(4, -3, -8); const g = new THREE.DirectionalLight(0xffb27a, 1.5); g.position.set(-6, 1.5, 3); c.scene.add(g, g.target); c.scene.add(f, f.target); }
  ship = shipModel(); ship.rotation.y = PI; c.scene.add(ship); L(.7); await nx(); man = astronaut(); c.scene.add(man); L(.9); await nx();
  arrows = [0, 1].map(i => { const G = new THREE.Group(), m = new THREE.MeshStandardMaterial({ color: 0xff7a3a, emissive: 0xff5a1a, emissiveIntensity: 1.3, roughness: .4 }), sh = mesh(new THREE.CylinderGeometry(.028, .028, 1, 18).translate(0, .5, 0), m, 0, 0, 0, { parent: G, cast: false }), h = mesh(new THREE.ConeGeometry(.078, .17, 28), m, 0, 0, 0, { parent: G, cast: false }); if (i) G.rotation.x = PI; G.L = l => { G.visible = l > .02; sh.scale.y = Math.max(.01, l - .10); h.position.y = l - .05; }; G.L(0); c.scene.add(G); return G; });
  for (let i = 0; i < 2; i++) { const l = c.label('', [0, 0, 0], { cls: 'bh-lb' }); l.on = false; lbl.push(l); }
  { const m = H.quad(60, 'vec2 q=mix(b.xy,b.zw,position.xy*.5+.5);gl_Position=vec4(q*2.-1.,0.,1.);vUv=position.xy*.5+.5;', 'uniform sampler2D t;uniform float k;varying vec2 vUv;void main(){vec2 q=abs(vUv-.5);float e=max(q.x-.488*1.,(q.y-.482));float r=length(max(q-vec2(.47,.455),0.));if(r>.03)discard;vec3 c=texture2D(t,vUv).rgb*k;c=mix(c,vec3(.55,.7,1.),smoothstep(.022,.027,r)*.9);gl_FragColor=vec4(c,1.);void(e);}'.replace('void(e);', '')); m.material.uniforms.t.value = H.in.rt.texture; m.visible = false; H.pin = m; c.scene.add(m); const I = H.in, f = H.up.clone().negate(), r0 = V3(1, 0, 0), u0 = r0.clone().cross(f).normalize(); I.cam = new THREE.Matrix3().set(r0.x, u0.x, -f.x, r0.y, u0.y, -f.y, r0.z, u0.z, -f.z); }
  c.on(tick); snd = new Snd(document.getElementById('kSnd')); snd.bed('hum', { f: 74, q: 3, v: .16, lfo: .1 }); snd.bed('wind', { f: 260, q: .5, v: .03, lfo: .07 }); setX(10); setCam(true); if (og) ogShot(); window.V = { S, st, c, H, set, go, act, get fall() { return fall; }, set fall(v) { fall = v; }, setX, startFall, resetFall, VIEW, ship, man, auto: start, snap(x) { st.x = xs = x; xg = null; } }; c.start(); L(1);
}
// ── 操作
export function resetFall(keep) { if (!fall) return; fall = null; done = 0; man.visible = S.tab !== 'ship'; if (!keep) hooks.mode?.(); }
export function setX(v, glide) { resetFall(); v = clamp(v, 1.001, 1001); if (glide) xg = v; else { xg = null; st.x = v; } S.k = x2k(glide ? v : v); S.jump = ''; hooks.mark?.(); }
export function setMass(m, p) { resetFall(); st.m = m; st.preset = p || null; S.pre = p || ''; S.m = +Math.log10(m).toFixed(2); hooks.mark?.(); }
export function startFall() { xg = null; S.tab = 'fall'; fall = null; hooks.mark?.(); fall = fallStart(); done = 0; hooks.mode?.(); snd.hit({ f: 120, dur: 1.4, v: .4 }); snd.vol('wind', .16, 1); }
export const act = () => { if (S.tab === 'fall') { if (fall && fall.phase < 5) return; startFall(); } else startFall(); };
export const set = { tab: v => { if (v === S.tab) return; S.tab = v; resetFall(); S.cam = 'hole'; if (v === 'fall' && st.x > 30) setX(10, true); }, pre: v => setMass(PRE[v].m, v), m: v => { const n = Math.pow(10, v); setMass(n, Object.keys(PRE).find(k => Math.abs(Math.log10(PRE[k].m) - v) < .004)); S.m = v; }, k: v => { S.k = v; setX(Math.pow(1000, v / 1000)); S.k = v; }, h: v => { S.h = v; st.h = v / 100; }, jump: v => { setX(+v, true); S.jump = v; }, cam: v => S.cam = v };
export const fmt = { k: () => `rsの${fmtX(xg ?? st.x)}倍`, m: () => st.m === 10 ? '太陽の10倍' : `太陽の約${jp(st.m, 3)}倍`, h: v => `${v}cm` };
export const go = { kGo: () => act(), kBack: () => { resetFall(); setX(10, false); }, kSync: () => { clockF = clockS = 0; } };
// ── 1コマ
function tick(dt, t) {
  T = t; if (xg != null) { const a = Math.log(st.x), b = Math.log(xg), d = b - a; st.x = Math.abs(d) < .004 ? xg : Math.exp(a + Math.sign(d) * Math.min(Math.abs(d), dt * lerp(.5, 1.9, clamp(Math.abs(d) / 1.4)))); if (st.x === xg) xg = null; hooks.live?.(); }
  clockF += dt * 600; clockS += dt * 600 * dil(st.x); if (fall && fall.phase < 5) { fallStep(fall, dt); if (fall.phase === 5) { hooks.mode?.(); hooks.end?.(); } }
  const v = vn(); if (S.tab === 'body' && !fall) { const kt = Math.round(stretchOf(tideG(st.x)).S * 4) / 4; if (man.kt !== kt) { man.kt = kt; if (v === 'body') setCam(false); } } if (v !== lastV) { setCam(lastV === '' || (v === 'out') !== (lastV === 'out')); lastV = v; }
  // 景色：見る人の場所と動き
  let X, e, vv; if (fall) { X = Math.max(.02, fall.xA); const E = Math.sqrt(1 - 1 / fall.x0); e = E; vv = Math.sqrt(Math.max(0, E * E - (1 - 1 / X))); const k = sm(fall.s / .8); H.fov = lerp(H.fov, lerp(fovOf(fall.x0), 112, sm(fall.s / 3)), Math.min(1, dt * 3)); void k; } else { xs = Math.exp(damp(Math.log(xs), Math.log(st.x), 9, dt)); X = xs; e = Math.sqrt(1 - 1 / X); vv = 0; H.fov = damp(H.fov, fovOf(X), 5, dt); }
  { // 近い時は、黒い丸のふちが画面に入るように、景色だけを外がわへ回す
    const xx = Math.max(1.001, X), A0 = Math.asin(clamp(2.598 * Math.sqrt(1 - 1 / xx) / xx)), A = xx < 1.5 ? PI - A0 : A0, asp = c.w / c.h, hf = Math.atan(Math.tan(Math.min(150, H.fov) * PI / 360) * asp); H.turn = damp(H.turn, fall || S.cam === 'out' ? 0 : Math.max(0, A - hf * .42), 4, dt); }
  if (fall && fall.phase >= 3) { done += dt; if (done > 1.6 && !H.far) { H.far = true; hooks.say?.('ここからは、遠くから見たようす', '落ちた人は、地平面の手前で、おそく赤く暗くなっていく', 5); } } else if (H.far) H.far = false; if (H.far) { X = H.in.x; e = Math.sqrt(1 - 1 / X); vv = 0; H.fov = lerp(23, 17, sm((done - 1.6) / 6)); H.turn = 0; }
  H.x = X; H.e = e; H.v = vv; const end = fall ? (fall.xA <= .02 ? 1 : sm((.10 - fall.xA) / .08)) : 0; H.M.uniforms.gain.value = damp(H.M.uniforms.gain.value, H.far ? 1 : fall ? (end >= 1 ? 0 : (1 - end * .9) * .72) : 1, 6, dt); 
  // 円盤の光の強さ（近いほど明るい）
  const lk = fall && fall.xA < 1 ? .25 : clamp(1.35 - Math.log10(Math.max(1, X)) * .42, .28, 1.3) * (X < 1.4 ? clamp((X - 1) / .4 * .8 + .2) : 1); lightW.intensity = damp(lightW.intensity, 4.2 * lk, 4, dt); lightC.intensity = damp(lightC.intensity, fall && fall.xA < .02 ? .2 : 1.15, 3, dt);
  const body = S.tab !== 'ship', far = fall && (fall.phase >= 3); ship.visible = !body; man.visible = body && !(fall && end >= 1); ship.tick(dt, t, xg != null ? 1 : .55); if (ship.visible) { ship.position.set(-.75 + Math.sin(t * .31) * .06, -.45 + Math.sin(t * .47) * .07, 0); ship.rotation.set(-.16 + Math.sin(t * .27) * .012, PI - .62 + Math.sin(t * .21) * .02, .20 + Math.sin(t * .23) * .03); shk = damp(shk, xg != null ? 1 : 0, 3, dt); ship.position.y += Math.sin(t * 43) * .006 * shk; }
  if (body) { const g = tideG(fall ? Math.max(X, .02) : st.x), Q = stretchOf(g), k = damp(man.k ?? 1, Q.S, 5, dt), w = damp(man.w ?? 1, Q.wS, 5, dt), sc = st.h / 1.5 * 1.0; man.k = k; man.w = w; const A = S.tab === 'fall'; man.rotation.set(A ? .55 + Math.sin(t * .4) * .05 : .02, A ? .35 + Math.sin(t * .23) * .25 : -.35 + Math.sin(t * .3) * .10, Math.sin(t * .37) * (A ? .10 : .02), 'YXZ'); man.position.set(A ? .55 : 0, A ? .1 : 0, A ? -.2 : 0); man.scale.set(w * sc, k * sc, w * sc); const lg = Math.log10(Math.max(g, 1e-12)), al = A ? 0 : (clamp((lg + 3) / 5) * .62 + (lg > -3 ? .16 : 0)) * .8, hh = .5 * k * sc; arrows[0].position.set(0, hh + .05, 0); arrows[1].position.set(0, -hh - .05, 0); arrows.forEach(a => a.L(damp(a.l ?? 0, al, 6, dt))); arrows.forEach(a => a.l = damp(a.l ?? 0, al, 6, dt)); lbl[0].show(!A && !fall && S.cam !== 'out'); if (lbl[0].on) { lbl[0].p.set(-.38, .1, 0); lbl[0].set(`頭と足の差：地球の重力の${bai(g)}`); } } else { arrows.forEach(a => a.L(0)); lbl.forEach(l => l.show(false)); }
  // 小さな窓：遠くから見た、落ちる人
  const I = H.in, on = !!fall, farV = H.far; I.on = on; H.pin.visible = on && !farV; if (on) { const W = c.canvas.clientWidth, h = c.canvas.clientHeight, pw = Math.min(270, W * .46), ph = pw / 1.5, m = W < 560 ? 10 : 16, tp = W < 560 ? 172 : 84; const px = W < 560 ? m : W - pw - m; H.pin.material.uniforms.b.value.set(px / W, 1 - (tp + ph) / h, (px + pw) / W, 1 - tp / h); const r = fall.xB, b = Math.max(2.6, Math.sqrt(r * r + r + 4.75 * Math.exp(-(r - 1) * 1.3))), ta = b / I.x, u = I.M.uniforms, z = fall.z, k = clamp(1 / (1 + Math.log10(Math.max(1, z)) * 1.1)), dim = z > 1e4 ? 0 : clamp(1.15 - Math.log10(Math.max(1, z)) * .30); u.ship.value.set(ta * .93, ta * .30, .017, dim * 2.4); u.shipC.value.set(1, lerp(.10, .95, k * k), lerp(.02, .9, k * k * k)); const U = H.M.uniforms; if (farV) { U.ship.value.set(ta * .93, ta * .30, .017, dim * 2.4 * U.gain.value); U.shipC.value.copy(u.shipC.value); } else U.ship.value.w = 0; hooks.pip?.(farV ? (W < 560 ? 10 : W - pw - m) : W < 560 ? 10 : W - pw - m, tp, pw, ph); } else H.M.uniforms.ship.value.w = 0;
  snd.freq('wind', 200 + 500 * clamp(2 / X)); snd.vol('hum', .10 + .16 * clamp(3 / X), .4); hooks.data?.(); void far;
}
// ── 通し再生
let keep = null; const TR = tour(S, hooks, [
  { s: 7, a: '宇宙船で、ブラックホールへ', b: 'rsの30倍。天の川の中に、小さな光の輪が見える', f: () => { keep = [st.x, st.preset || 'sgr']; resetFall(); S.tab = 'ship'; S.cam = 'hole'; setMass(PRE.sgr.m, 'sgr'); setX(30); xs = 30; } },
  { s: 8, a: 'のぼって見える円盤は、うしろがわ', b: '重力が光を曲げるので、かくれているはずの奥が、上に見える', f: () => { setX(9, true); } },
  { s: 8, a: '近づくと、時計がおくれる', b: 'rsの3倍で、遠くの81.65%の速さ', f: () => { setX(3, true); } },
  { s: 7.5, a: '光子球。空の半分が、まっくらに', b: 'rsの1.5倍では、光も円をえがいて回る', f: () => { setX(1.5, true); } },
  { s: 7, a: '軽いブラックホールでは…', b: '頭と足の重力の差で、体が引きのばされる（スパゲッティ化）', f: () => { S.tab = 'body'; setMass(PRE.star.m, 'star'); setX(200); xs = 200; setTimeout(() => S.auto && setX(40, true), 900); } },
  { s: 18.5, a: 'いて座A*に、落ちてみる', b: '落ちる人は地平面を通りすぎる。遠くの人には、手前で止まって赤く消えていくように見える', f: () => { setMass(PRE.sgr.m, 'sgr'); setX(6); xs = 6; startFall(); } },
], () => { resetFall(); S.tab = 'ship'; if (keep) { setMass(PRE[keep[1]].m, keep[1]); setX(10); } hooks.say?.('宇宙船を動かしてみよう', '「距離」のスライダーで、近づける', 4); hooks.mode?.(); });
export const start = () => TR.start(); export { start as auto };
export const halt = () => { if (TR.stop()) { hooks.mark?.(); hooks.mode?.(); } };
function ogShot() { st.x = xs = 7.4; S.k = x2k(7.4); H.scale = 1; H.M.uniforms.stg.value = 1.5; VIEW.ship = () => cam([3.0, 1.7, 12.6], [.85, 1.75, 0], 38); setCam(true); c.on(() => { H.fov = 50; ship.position.set(-.55, -.55, 0); ship.rotation.set(-.18, PI - .70, .22); }); }
void a1; void q0; void UP; void xSpag; void f3; void bhName; void LIMIT_G; void look; void lookT; void yaw; void warp; void lastX;
