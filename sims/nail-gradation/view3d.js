// グラデーションネイル：主役の3D（組み立て・動き・操作）
import { Cine, THREE, V3, clamp, lerp, damp, ease, reduced, smooth } from '../../assets/cine/core.js';
import { Snd } from '../../assets/cine/sound.js';
import * as P from './pigment.js';
import { Nails, Paint, SIZE, height } from './nail.js';
import { Stage, mood } from './stage.js';
import { PAL, DIRS, SHAPES, FINS } from './palette.js';
window.__err = []; addEventListener('error', e => window.__err.push(e.message));
const $ = s => document.querySelector(s), $$ = s => [...document.querySelectorAll(s)], el = $('#view3d'), Q = new URLSearchParams(location.search), mob = matchMedia('(max-width:640px)').matches;
const c = window.c = new Cine(el, { fov: 27, near: .5, far: 60, look: 'studio', exposure: 1, bloom: .34, threshold: 2.2, ao: 0, dof: 0, grain: .009, shadow: 0, minDist: 5, maxDist: 26, minPh: -.02, maxPh: 1.0, wide: 1.55, squeeze: .30 });
// 色をくずさない仕上げ（白く明るい所だけ、なめらかにおさえる）。いつもの映画風の色変えは使わない
c.mFin.fragmentShader = c.mFin.fragmentShader.replace('c=aces(max(c,0.)*1.25);', '{c=max(c,0.);float pk=max(c.r,max(c.g,c.b)),st=.80;if(pk>st){float d=1.-st,np=1.-d*d/(pk+d-st);c*=np/pk;float g=1.-1./(.12*(pk-np)+1.);c=mix(c,vec3(np),g);}}').replace('c=mix(c,c*c*(3.-2.*c),con);', 'c=mix(c,c*c*(3.-2.*c),con);c+=(h12(gl_FragCoord.xy*1.7+fract(time*3.1)*97.)-.5)/255.;');
c.look({ lift: [0, 0, 0], gain: [1, 1, 1], sat: 1.03, con: .04, vig: 0 });
c.mCoc.fragmentShader = c.mCoc.fragmentShader.replace('-1.,1.));}', '-1.,0.));}');   // ぼかすのは手前だけ（奥はもともとグラデーション）
c.mFin.needsUpdate = c.mCoc.needsUpdate = true;
// みんなで使う光の値
const U = { eA: { value: V3(1, .8, .8) }, eB: { value: V3(1, .8, .9) }, eC: { value: V3(.8, .7, .8) }, eT: { value: V3(1, 1, 1) }, eR: { value: 0 }, lamp: { value: 0 }, L1: { value: V3(-.62, .55, .62).normalize() }, L2: { value: V3(.80, .22, .56).normalize() }, L3: { value: V3(.1, .85, -.45).normalize() } };
const paint = new Paint(c.r), nails = new Nails(c, paint, U), NU = nails.U, stage = new Stage(c, U);
// ── 並べる
// スマホは、5本をおうぎ形に近づけて大きく見せる
const POS = mob ? [[-1.62, .66, .95, -.20, .26, .16], [-1.36, 2.98, -.05, -.16, .15, .07], [0, 3.34, -.25, -.15, 0, 0], [1.34, 3.02, -.05, -.16, -.15, -.07], [1.72, .92, .95, -.20, -.25, -.16]] : [[-3.10, .62, .62, -.20, .24, .20], [-1.62, 1.12, .14, -.16, .10, .09], [0, 1.34, 0, -.15, 0, 0], [1.56, 1.16, .12, -.16, -.10, -.09], [2.90, .78, .56, -.20, -.22, -.20]];
nails.list.forEach((n, i) => { const p = POS[i]; n.root.position.set(p[0], p[1], p[2]); n.b = p; if (mob && p[1] > 2) n.fy.value = 1.55; });
stage.jars(mob ? [[-.35, 2.5, .62], [-2.35, 3.3, .62], [2.25, 3.2, .62]] : [[3.15, 2.3, .82], [-3.95, 2.1, .82], [-2.85, 2.95, .82]]); stage.brush(); stage.lampArch(); stage.magnet();
const tv = V3(), tq = new THREE.Quaternion();
function pose(t, dt) {
  const k = reduced() ? 0 : 1; nails.list.forEach((n, i) => { const b = n.b, w = Math.sin(t * .62 - i * .55) * .10 * k * (1 - still), hv = n.hv = damp(n.hv || 0, n.on ? 1 : 0, 6, dt); n.root.rotation.set(b[3] + Math.sin(t * .47 - i * .4) * .025 * k * (1 - still), b[5] + w, b[4], 'ZYX'); n.root.position.y = b[1] + hv * .07; n.m.material.uniforms.hi.value = hv; }); nails.sync(); stage.sync();
}
let still = 0, stillT = 0;

// ───────── いまの設定 ─────────
const S = window.S = { pal: 'yuuyake', c: [...PAL[0].c], sh: PAL[0].sh, fin: 'gloss', dir: 0, rev: 0, blur: .42, coats: 3, edge: 0, shape: 'oval', mix: 'gel', dark: 0, magPos: .55, magAng: 0, magKind: 'bar', film: 330, mode: 'auto', two: 0 };
let gels = [], auto = 0;
const setV4 = (v, a, o) => v.set(a[o], a[o + 1], a[o + 2], a[o + 3]);
function colors(dur = .9) {   // 色を変える：いまの色から、なめらかに移す
  gels = S.c.map(h => P.gel(h, S.sh)); const f = [], now = NU; gels.forEach((g, i) => { for (const [u, k, o] of [['Ka', 'K', 0], ['Kb', 'K', 4], ['Sa', 'S', 0], ['Sb', 'S', 4]]) { const v = now[u].value[i], a = v.clone(), b = new THREE.Vector4(); setV4(b, g[k], o); f.push(t => v.lerpVectors(a, b, t)); } const v = now.C.value[i], a = v.clone(), b = V3(...g.rgb); f.push(t => v.lerpVectors(a, b, t)); });
  const m = mood(S.c, S.dark), add = (v, b) => { const a = v.clone(); f.push(t => v.lerpVectors(a, b, t)); }; m.bg.forEach((b, i) => add(stage.bg.material.uniforms.b.value[i], b)); for (const n of ['eA', 'eB', 'eC', 'eT']) add(U[n].value, m[n]);
  const num = (u, b) => { const a = u.value; f.push(t => u.value = lerp(a, b, t)); }; num(stage.bg.material.uniforms.dk, S.dark); num(stage.sh.material.uniforms.dk, S.dark); num(NU.sheer, S.sh); num(nails.FU.dk, S.dark); { const w = stage.white.color, a = w.clone(), b = new THREE.Color(S.dark ? 0x3a3950 : 0xfaf6f4); f.push(t => w.lerpColors(a, b, t)); }
  const avg = P.paint(gels, [.3, .5, .5]); stage.sh.material.uniforms.tc.value.forEach(v => add(v, V3(...avg))); const sk = P.toLab(g2(1)), skn = S.dark ? P.fromLab([.34, sk[1] * .25, sk[2] * .25]) : P.fromLab([.965, sk[1] * .16 + .010, sk[2] * .16 + .008]); add(nails.FU.skin.value, V3(...skn)); add(nails.FU.glowC.value, V3(...avg));
  gels.forEach((g, i) => { const o = stage.jar[i].m.color, b = g.clear ? P.hex2lin('#fff3ee') : P.paint([g], [2.2]), a = [o.r, o.g, o.b]; f.push(t => o.setRGB(...b.map((v, k) => lerp(a[k], v, t)))); });
  const li = P.toLab(g2(2)), tn = P.fromLab([Math.max(.80, li[0]), li[1] * .75, li[2] * .75]).map(v => Math.max(.02, v)); add(NU.mtint.value, V3(...tn).multiplyScalar(1.15)); add(NU.ltint.value, V3(...P.fromLab([.90, li[1] * .35, li[2] * .35 + .012])));
  colors.stop?.(); if (!dur) { f.forEach(q => q(1)); stage.env(); } else colors.stop = c.tween(dur, t => f.forEach(q => q(t)), { e: ease.io, end: () => stage.env() });
}
const g2 = i => P.hex2lin(S.c[i] || '#ffe9ee');
function finish(dur = .8) { const T = { matte: S.fin === 'matte' ? 1 : 0, mag: S.fin === 'magnet' ? 1 : 0, aur: S.fin === 'aurora' ? 1 : 0, lam: S.fin === 'glitter' ? .85 : 0 }, f = Object.entries(T).map(([k, b]) => { const a = NU[k].value; return t => NU[k].value = lerp(a, b, t); }); finish.stop?.(); if (!dur) f.forEach(q => q(1)); else finish.stop = c.tween(dur, t => f.forEach(q => q(t))); }
function mixing(dur = .6) { const b = new THREE.Vector4(...['gel', 'light', 'screen', 'eye'].map(k => k === S.mix ? 1 : 0)), v = NU.mixW.value, a = v.clone(); mixing.stop?.(); if (!dur) v.copy(b); else mixing.stop = c.tween(dur, t => v.lerpVectors(a, b, t)); }
function mag(snap) { const a = S.magAng * Math.PI / 180, y = lerp(.25, 2.75, S.magPos), ln = S.magKind === 'bar'; magT.p.set(0, y, ln ? .62 : .72); magT.a.set(Math.cos(a), Math.sin(a), 0); magT.m.set(ln ? -Math.sin(a) : 0, ln ? Math.cos(a) : 0, ln ? 0 : 1); NU.mline.value = ln ? 1 : 0; if (snap) { NU.mp.value.copy(magT.p); NU.ma.value.copy(magT.a); NU.mm.value.copy(magT.m); } }
const magT = { p: V3(), a: V3(1, 0, 0), m: V3(0, 1, 0), show: 0 };
const pat = () => ({ two: S.two, dir: S.dir, blur: S.blur, coats: S.coats, rev: S.rev, edge: S.edge });
const repaint = (sec = 1.1) => { if (S.mode === 'auto') auto = Math.max(auto, sec); };

c.on((dt, t) => {
  still = damp(still, stillT, 4, dt); if (auto > 0 && S.mode === 'auto') { auto -= dt; paint.auto(pat(), auto <= 0 ? 1 : 1 - Math.exp(-dt * 7)); }
  if (soft > 0 && S.mode === 'hand') { soft -= dt; paint.soft(-1, [0, 0], [1, 1], 1, .028, .35); }
  pose(t, dt); const k = reduced() ? 0 : 1; U.eR.value = Math.sin(t * .23) * .20 * k; const r = U.eR.value; U.L1.value.set(-.62 * Math.cos(r) + .62 * Math.sin(-r), .55, .62 * Math.cos(r) + .62 * Math.sin(r)).normalize();
  const g = 1 - Math.exp(-dt * 5); NU.mp.value.lerp(magT.p, g); NU.ma.value.lerp(magT.a, g).normalize(); NU.mm.value.lerp(magT.m, g).normalize();
  const b = stage.bg.material.uniforms; b.time.value = t * k + 20; b.asp.value = c.cam.aspect; tv.set(0, 0, -7).project(c.cam); b.hz.value = clamp(tv.y, -1.2, .4); 
  const o = stage.sh.material.uniforms.o.value; nails.list.forEach((n, i) => o[i].set(n.b[0], n.b[2], .95 + .16 * n.s[0], 0));
  // 磁石の模型：動かしている間だけ、まん中の爪の前に出す
  const mg = stage.mg; magT.show = Math.max(0, magT.show - dt); const ms = mg.ms = damp(mg.ms || 0, magT.show > 0 && S.fin === 'magnet' ? 1 : 0, 7, dt); mg.visible = ms > .01; if (mg.visible) { const n = nails.list[2]; n.root.updateMatrixWorld(); mg.position.copy(NU.mp.value).add(tv.set(0, 0, .12 + (1 - ms) * 2.2)).applyMatrix4(n.root.matrixWorld); mg.quaternion.setFromRotationMatrix(n.root.matrixWorld); mg.rotateZ(Math.atan2(NU.ma.value.y, NU.ma.value.x)); mg.bar.visible = S.magKind === 'bar'; mg.dot.visible = !mg.bar.visible; mg.scale.setScalar(.35 + .65 * ms); }
});
let soft = 0; const setSoft = v => { soft = v; }, setStill = v => { stillT = v; }, setAuto = v => { auto = v; };
// 5本が横に入りきる距離を、画面の形から出す（w＝見せたい横幅の半分）
const fit = (w, min = 0) => Math.max(min, w / (Math.tan(c.cam.fov * Math.PI / 360) * c.cam.aspect));
const HOME = { tgt: mob ? [0, 2.95, 0] : [-.05, 2.2, 0], get dist() { return mob ? fit(3.12, 11) : fit(4.62, 11.5); }, th: 0, ph: mob ? .10 : .115 };
window.__t = { S, P, paint, nails, stage, U, NU, c, colors, finish, mag, repaint };
export { fit, setSoft, setStill, setAuto, c, S, P, paint, nails, stage, U, NU, HOME, colors, finish, mixing, mag, magT, repaint, pat, $, $$, el, Q, mob, PAL, DIRS, SHAPES, FINS, SIZE, height };
colors(0); finish(0); mag(true); nails.shape('oval', 0); paint.auto(pat(), 1);
c.view({ ...HOME, dist: HOME.dist * .72, th: -.42, ph: .20 }, { snap: true }); c.view(HOME, { k: 1.1 });
c.start();
