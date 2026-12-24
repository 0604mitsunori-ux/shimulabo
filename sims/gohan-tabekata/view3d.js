// ご飯の食べ方：主役の3D（①口の中 ②体の旅 ③はし ④お膳）。数字の計算はページ側の window.GT だけが持つ
// 大きさは見やすいように強調した模式図。①の1目もり＝約1cm、③も1目もり＝1cm
import { createView } from '../../assets/three/sim3d.js';
import { animator, ease, sprite } from '../../assets/three/anim3d.js';
import { rbox, brain, clock } from '../../assets/three/kit3d.js';
import { THREE, V3, cl, mix, sm, rng, X, merge, tex, glow, glass, limb, jawGeo, gumCurve, riceGeo } from './parts.js?v=2';
const GT = window.GT, $ = id => document.getElementById(id), el = $('view3d'), REDUCE = GT.reduce, PI = Math.PI;
const mobileW = matchMedia("(max-width:640px)").matches, VW = {
  mouth: { tgt: [1.3, mobileW ? .1 : -.3, -.3], dist: 13.9, mk: .88, th: 1.04, ph: .36 },
  body: { tgt: [-.1, 4.6, 0], dist: 17.4, th: .22, ph: .06, mk: .7 },
  side: { tgt: [-3.6, -1.6, 0], dist: 30, th: -.12, ph: .24, mk: 1 }, front: { tgt: [-5, -1.6, 0], dist: 25, th: -1.12, ph: .3, mk: .9 }, self: { tgt: [-3, -1.6, 0], dist: 29, th: .92, ph: .82, mk: .9 },
  tray: { tgt: [0, .3, .3], dist: 14.6, th: .1, ph: .92, mk: .93 }, order: { tgt: [0, 1.15, -1.3], dist: 16.4, th: .16, ph: .56, mk: .93 },
};
const v = createView(el, { views: VW, bg: 0xfdeccd, near: .3, far: 200, minDist: 5, maxDist: 60, shadows: true });
const { scene, camera, renderer, cam, goal, mobile } = v, A = animator(v);
if (mobile) for (const k in VW) if (VW[k].mk) VW[k].dist *= VW[k].mk;
renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = 1.16;
scene.background = tex(8, 256, (g, w, h) => { const q = g.createLinearGradient(0, 0, 0, h); q.addColorStop(0, '#fffaf0'); q.addColorStop(.6, '#fdeccd'); q.addColorStop(1, '#f0cf9c'); g.fillStyle = q; g.fillRect(0, 0, w, h); });
const M = (c, o = {}) => new THREE.MeshStandardMaterial({ color: c, roughness: .62, ...o }), VC = (o = {}) => new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .5, ...o });
const mesh = (p, g, m, x = 0, y = 0, z = 0, s = true) => { const o = new THREE.Mesh(g, m); o.position.set(x, y, z); o.castShadow = o.receiveShadow = s; p.add(o); return o; };
const inst = (p, g, m, n, s = true) => { const o = new THREE.InstancedMesh(g, m, n); o.instanceMatrix.setUsage(THREE.DynamicDrawUsage); o.frustumCulled = false; o.castShadow = s; o.receiveShadow = s; p.add(o); return o; };
const G = [0, 1, 2, 3].map(() => { const g = new THREE.Group(); g.visible = false; scene.add(g); return g; }), L = [[], [], [], []];
const lab = (i, t, p, o) => { const l = v.label(t, p, o); l.show = false; L[i].push(l); return l; };
const m4 = new THREE.Matrix4(), q4 = new THREE.Quaternion(), e4 = new THREE.Euler(), s4 = V3(), p4 = V3(), wv = V3(), HIDE = new THREE.Matrix4().makeScale(0, 0, 0);
const R = rng(77);
v.hemi.color.set(0xfffaf2); v.hemi.groundColor.set(0xd9b48c); v.sun.color.set(0xfff0d8);
function light(pos, tgt, S, hemi, sun, nb) { v.sun.position.set(...pos); v.sun.target.position.set(...tgt); v.hemi.intensity = hemi; v.sun.intensity = sun; const c = v.sun.shadow.camera; c.left = c.bottom = -S; c.right = c.top = S; c.near = 1; c.far = 80; c.updateProjectionMatrix(); v.sun.shadow.normalBias = nb; }
const LIT = [() => light([14, 13, 12], [0, 0, -1], 9, 1.55, 2.5, .05), () => light([8, 16, 14], [0, 4, 0], 8, 1.9, 2.2, .04), () => light([-8, 26, 16], [-3, -3, 0], 20, 1.7, 2.5, .08), () => light([-7, 15, 7], [0, 0, -1], 9, 1.5, 2.6, .04)];

// ================= ① 口の中 =================
const g0 = G[0], HINGE = V3(0, 1.1, -8.4), low = new THREE.Group(); low.position.copy(HINGE); g0.add(low); const lowIn = new THREE.Group(); lowIn.position.copy(HINGE).negate(); low.add(lowIn);
const toothM = VC({ roughness: .28, emissive: 0xfff2d8, emissiveIntensity: .12 }), gumM = M(0xe08286, { roughness: .42 }), inM = M(0xb84f55, { roughness: .6 }), skinM = M(0xf2c39c, { roughness: .75 }), lipM = M(0xd9776f, { roughness: .5 });
mesh(g0, jawGeo(1), toothM); mesh(lowIn, jawGeo(-1), toothM);
const gumG = new THREE.TubeGeometry(gumCurve(1, 0), 64, .62, 12); { const a = mesh(g0, gumG, gumM, 0, 1.28, 0); a.scale.y = 1.05; const b = mesh(lowIn, gumG, gumM, 0, -1.3, 0); b.scale.y = 1.1; for (const [p, y] of [[g0, 1.28], [lowIn, -1.3]]) for (const s of [-1, 1]) { const q = gumCurve(1, y).getPoint(s < 0 ? 0 : 1); mesh(p, new THREE.SphereGeometry(.62, 12, 10), gumM, q.x, q.y, q.z); } }
{ const pal = new THREE.SphereGeometry(1, 30, 12, 0, PI * 2, 0, PI / 2), a = mesh(g0, pal, M(0xd9797c, { side: THREE.DoubleSide, roughness: .5 }), 0, 1.35, -2.4); a.scale.set(2.7, 1.5, 4.6); a.castShadow = false; }
{ const f = mesh(lowIn, new THREE.SphereGeometry(1, 26, 10, 0, PI * 2, PI / 2, PI / 2), inM, 0, -1.3, -2.4); f.scale.set(2.6, .8, 4.6); }
// 舌（先を上げ下げできる）
const tongue = limb(M(0xe4868a, { roughness: .4 }), { seg: 30, side: 20, flat: .5, parent: lowIn }), setTongue = u => tongue.set([V3(0, -2.2, -6.6), V3(0, -.75, -5), V3(0, -.42, -2.6), V3(0, -.62 + u * .5, -.2), V3(0, -.95 + u * 1.2, 1.5)], [1.5, 1.85, 1.95, 1.75, .95], V3(0, 1, 0)); setTongue(0);
// 横顔の板（うしろに置く）。下あごは一緒に動く
{ const sh = pts => { const s = new THREE.Shape(); s.moveTo(-pts[0][0], pts[0][1]); s.splineThru(pts.slice(1).map(p => new THREE.Vector2(-p[0], p[1]))); return s; }, ex = { depth: .5, bevelEnabled: true, bevelSize: .16, bevelThickness: .16, bevelSegments: 3, curveSegments: 60 };
  const up = new THREE.Shape(); up.moveTo(9, 1.2); up.lineTo(-2.9, 1.15); up.splineThru([[-3.65, 1.55], [-3.75, 2.15], [-3.3, 2.6], [-3.2, 3.1], [-3.6, 3.35], [-4.6, 3.5], [-4.95, 4.1], [-4.1, 5.4], [-3, 7.2], [-3.1, 8.6], [-3.5, 10], [-3.2, 13]].map(p => new THREE.Vector2(...p))); up.lineTo(11, 13); up.lineTo(11, 1.2);
  const dn = new THREE.Shape(); dn.moveTo(9.4, 1); dn.lineTo(9.4, -9); dn.lineTo(4.4, -9); dn.splineThru([[4, -6.6], [2, -5.6], [-1.6, -5.7], [-3, -5], [-3.3, -4], [-2.75, -3], [-3.35, -2.2], [-3.45, -1.6], [-2.8, -1.2]].map(p => new THREE.Vector2(...p))); dn.lineTo(7.4, .9);
  const mk = (p, s) => { const o = mesh(p, new THREE.ExtrudeGeometry(s, ex), skinM, -4.15, 0, 0); o.rotation.y = PI / 2; o.castShadow = false; return o; }; mk(g0, up); mk(lowIn, dn);
  const bk = mesh(g0, new THREE.PlaneGeometry(12, 6), inM, -3.98, 0, -3.4); bk.rotation.y = PI / 2; bk.castShadow = false;
  mesh(g0, new THREE.SphereGeometry(.24, 14, 10), M(0x3a2415), -3.5, 7, 1.7).scale.set(.5, 1.25, 1); }
// ご飯つぶ：1つぶが、かむほど小さなかけらに分かれる
const NG = GT.grains, NK = Math.ceil(GT.pieces(50)) + 1, riceM = M(0xffffff, { roughness: .35, emissive: 0xffffff, emissiveIntensity: .16 }), grains = inst(lowIn, riceGeo(6, 4), riceM, NG * NK, false); grains.castShadow = !mobile; grains.receiveShadow = true;
const pile = V3(2.4, .85, -.6), ball = V3(1.75, 1.0, -.7), GR = [];
for (let i = 0; i < NG; i++) { let a, b, c; do { a = R() * 2 - 1; b = R() * 2 - 1; c = R() * 2 - 1; } while (a * a + b * b + c * c > 1); GR.push({ p: V3(a * 1.3, b * .85, c * 2.15), e: [R() * 6, R() * 6, R() * 6], j: R(), k: [] }); for (let j = 0; j < NK; j++) { do { a = R() * 2 - 1; b = R() * 2 - 1; c = R() * 2 - 1; } while (a * a + b * b + c * c > 1); GR[i].k.push([V3(a, b, c), V3(R() - .5, R() - .5, R() - .5).normalize(), R()]); } }
const wet = mesh(lowIn, new THREE.SphereGeometry(1, 28, 18), new THREE.MeshStandardMaterial({ color: 0xa9def0, emissive: 0x7cc9ea, emissiveIntensity: .35, transparent: true, opacity: .3, roughness: .08, depthWrite: false }), 0, 0, 0, false);
const drops = inst(g0, new THREE.SphereGeometry(1, 8, 6), M(0x7cc9ea, { roughness: .08, emissive: 0x2a7fa8, emissiveIntensity: .25 }), 16, false);
// ご飯を運ぶはし
const feed = new THREE.Group(); g0.add(feed); for (const s of [-1, 1]) { const o = mesh(feed, new THREE.CylinderGeometry(.16, .28, 14, 10), M(0xa5402a, { roughness: .35 }), .2, .15 + s * .75, 7.4); o.rotation.x = PI / 2 - s * .035; }
// 虫めがね：1つぶが何こに分かれたか
scene.add(camera); const lens = new THREE.Group(); camera.add(lens); lens.visible = false;
{ const d = new THREE.Mesh(new THREE.CircleGeometry(1, 48), new THREE.MeshBasicMaterial({ color: 0x9a4b3a, toneMapped: false })); d.position.z = -.5; const r = new THREE.Mesh(new THREE.TorusGeometry(1.02, .075, 12, 56), M(0xf09a2c, { roughness: .3 })); r.position.z = -.3; lens.add(d, r); }
const lensI = inst(lens, riceGeo(14, 10), M(0xffffff, { roughness: .4, emissive: 0xffffff, emissiveIntensity: .3 }), NK, false), lensP = []; for (let j = 0; j < NK; j++) { const a = j * 2.39996, r = Math.sqrt((j + .5) / NK); lensP.push([Math.cos(a) * r, Math.sin(a) * r, R() * 6]); }
const l0 = { rice: lab(0, 'ご飯つぶ', [0, 0, 0], { accent: true }), lens: lab(0, '1つぶは…', [0, 0, 0]), saliva: lab(0, 'だ液', [0, 0, 0]), mol: lab(0, '奥歯：すりつぶす', [0, 0, 0]), fr: lab(0, '前歯：かみ切る', [0, 0, 0]), ton: lab(0, '舌：まぜる', [0, 0, 0], { sub: true }) };
let jaw = .2, shownC = -1;
function mouth(t, dt) {
  const c = GT.c, ph = GT.ph, inn = ph === 'in', sw = ph === 'swal', mixK = sm(0, 30, c) * .82 + (sw ? .18 : 0), done = !inn && !sw && c >= GT.n;
  const beat = .5 + .5 * Math.cos(c * PI * 2), tgtJ = inn ? .1 + .2 * Math.sin(PI * cl(GT.pt * 1.15)) : sw ? .03 : done ? .3 : mix(.1, .05, mixK) + .19 * beat; jaw += (tgtJ - jaw) * Math.min(1, dt * 22 || 1); low.rotation.x = jaw; low.position.x = ph === 'chew' && !done ? .16 * Math.sin(c * PI * 2) : 0;
  setTongue(sw ? sm(0, .4, GT.pt) : .12 + .12 * Math.sin(t * 3));
  const gap = Math.max(.22, jaw * 7.4), squash = Math.min(1, gap / 1.6), C = wv.copy(pile).lerp(ball, mixK).clone(); let sc = 1;
  if (inn) { const k = ease.out(cl(GT.pt / .72)); C.lerpVectors(V3(.6, .9, 9.5), pile, k); feed.visible = GT.pt < .98; feed.position.set(C.x, C.y + .1, C.z - .6 + (GT.pt > .72 ? (GT.pt - .72) * 30 : 0)); } else feed.visible = false;
  if (sw) { const k = sm(.25, 1, GT.pt); C.lerp(V3(0, .1, -5.2), sm(.1, .55, GT.pt)); C.lerp(V3(0, -4.6, -7.2), sm(.55, 1, GT.pt)); sc = 1 - .35 * k; }
  // かけら
  const P = GT.pieces(inn ? 0 : c), sq = inn || sw ? 1 : mix(squash, 1, mixK * .8); let n = 0;
  for (let i = 0; i < NG; i++) { const g = GR[i], k = Math.max(1, Math.min(NK, Math.floor(P + g.j))), r = Math.pow(1 / k, 1 / 3), sprd = 1 + (1 - sq) * .45;
    for (let j = 0; j < k; j++) { const [b, d, w] = g.k[j]; p4.copy(g.p).addScaledVector(d, k > 1 ? .26 : 0); p4.x *= sprd; p4.z *= 1 + (sprd - 1) * .4; p4.y = p4.y * sq; s4.copy(b).multiplyScalar(1.22); p4.lerp(s4, mixK).multiplyScalar(sc).add(C); if (!inn && !sw) p4.y = Math.max(p4.y, .04) + (j ? 0 : 0); e4.set(g.e[0] + j, g.e[1] + j * 2, g.e[2]); q4.setFromEuler(e4); s4.set(.4 * r * (.85 + .3 * w), .19 * r, .185 * r); m4.compose(p4, q4, s4); grains.setMatrixAt(n++, m4); } }
  grains.count = n; grains.castShadow = !mobile && n < 1100; grains.instanceMatrix.needsUpdate = true;
  const S = inn ? 0 : cl(GT.saliva(c) / 2.4, 0, 1.25); wet.visible = S > .02; wet.position.copy(C); { const q = mix(1.5, 1.42, mixK) * sc; wet.scale.set(q * mix(1, .98, mixK), q * mix(.62 * sq + .1, .95, mixK), q * mix(1.5, 1, mixK)); } wet.material.opacity = .12 + .3 * S;
  for (let i = 0; i < 16; i++) { const u = (t * .55 + i / 16) % 1, side = i % 2, on = ph === 'chew' && !done; if (!on) { drops.setMatrixAt(i, HIDE); continue; } p4.copy(side ? V3(3.35, 1.75, -2.2 + (i % 5) * .3) : V3(.4, -.4, .7 - (i % 5) * .3)).lerp(wv.copy(C).add(V3(side ? .7 : -.6, .1, 0)), u * u * .6 + u * .4); p4.y += side ? 0 : Math.sin(u * PI) * .8; m4.makeScale(.15, .2, .15).setPosition(p4); drops.setMatrixAt(i, m4); } drops.instanceMatrix.needsUpdate = true;
  // 虫めがね
  const hh = Math.tan(17.5 * PI / 180) * 6, hw = hh * camera.aspect, rr = mobile ? .43 : .52; lens.position.set(hw - rr - .13, hh - rr - (mobile ? .72 : .14), -6); lens.scale.setScalar(rr);
  { const k = Math.round(GT.pieces(inn ? 0 : Math.floor(c + 1e-6))), r = Math.pow(1 / k, 1 / 3), sp = k === 1 ? 0 : mix(.42, .72, cl(k / 10)); for (let j = 0; j < NK; j++) { if (j >= k) { lensI.setMatrixAt(j, HIDE); continue; } const a = j * 2.39996 + .4, q = Math.sqrt((j + .5) / k) * sp; e4.set(.3, .2, lensP[j][2] * (k > 1 ? 1 : 0) + .35 + Math.sin(t * .8 + j) * .1); q4.setFromEuler(e4); p4.set(Math.cos(a) * q, Math.sin(a) * q, 0); s4.set(.66 * r, .32 * r, .3 * r); m4.compose(p4, q4, s4); lensI.setMatrixAt(j, m4); } lensI.instanceMatrix.needsUpdate = true; if (k !== shownC) { shownC = k; l0.lens.set(k === 1 ? '1つぶ' : '1つぶ → 約' + k + 'こ'); } }
  lens.updateWorldMatrix(true, false); wv.set(0, -1.42, 0).applyMatrix4(lens.matrixWorld); l0.lens.at(wv.x, wv.y, wv.z); l0.lens.show = lens.visible;
  p4.copy(C).applyMatrix4(lowIn.matrixWorld); l0.rice.at(p4.x, inn ? p4.y + 1.2 : p4.y + .45, inn ? p4.z : p4.z - 3.5); l0.rice.set(inn || c < 4 ? 'ご飯つぶ' : mixK > .75 || sw ? 'まとまったご飯' : 'かけら＋だ液'); l0.rice.show = !(sw && GT.pt > .5);
  l0.saliva.at(3.4, 2.35, -1.6); l0.saliva.show = ph === 'chew' && !done && c > 1; l0.mol.at(2.9, -3.7, -2.8); l0.mol.show = true; l0.fr.at(.6, -3.7, 3.0); l0.fr.show = true; l0.ton.at(0, -2.6, -7.4); l0.ton.show = !inn;
}

// ================= ② 体の旅 =================
const g1 = G[1], skin1 = glass(0xc9764a, .95, .1, 2.0), organ = (c, o = .5) => new THREE.MeshStandardMaterial({ color: c, roughness: .35, transparent: true, opacity: o, depthWrite: false, side: THREE.DoubleSide });
{ const b = (pts, rs, flat = 1, up) => { const l = limb(skin1, { seg: 34, side: 26, flat, parent: g1 }); l.castShadow = l.receiveShadow = false; l.renderOrder = 5; l.set(pts.map(p => V3(...p)), rs, up || V3(0, 0, 1)); return l; };
  b([[0, -1.6, 0], [0, .4, 0], [0, 2.2, 0], [0, 4.2, 0], [0, 5.45, 0], [0, 6.15, 0], [0, 6.75, 0], [0, 7.35, 0]], [1.75, 1.78, 1.5, 1.74, 1.98, 1.3, .5, .46], .66);
  const hd = new THREE.Mesh(new THREE.SphereGeometry(1, 40, 30), skin1); hd.scale.set(.93, 1.18, 1.05); hd.position.set(0, 8, .05); hd.renderOrder = 5; g1.add(hd); const ns = new THREE.Mesh(new THREE.SphereGeometry(.17, 14, 10), skin1); ns.scale.set(.8, 1.1, 1.2); ns.position.set(0, 7.92, 1.12); g1.add(ns);
  for (const s of [-1, 1]) { b([[s * 1.45, 5.85, 0], [s * 2.2, 4.7, .05], [s * 2.42, 2.8, .25], [s * 2.45, 1.0, .6]], [.6, .47, .38, .3]); const e = new THREE.Mesh(new THREE.SphereGeometry(.09, 12, 8), M(0x3a2415)); e.position.set(s * .33, 7.98, 1.0); g1.add(e); } }
const lipR = new THREE.Mesh(new THREE.TorusGeometry(.2, .065, 10, 26), lipM); lipR.scale.set(1.3, .7, 1); lipR.position.set(0, 7.45, .95); g1.add(lipR);
const br = brain({ color: 0xf0aeb0 }); br.scale.setScalar(.7); br.position.set(0, 8.16, -.12); br.traverse(o => { if (o.isMesh) { o.castShadow = false; o.material = o.material.clone(); } }); g1.add(br);
const trach = mesh(g1, new THREE.TubeGeometry(new THREE.CatmullRomCurve3([V3(0, 7.02, .3), V3(0, 6.4, .38), V3(0, 5.3, .3)]), 20, .15, 10), organ(0x6fb7dd, .5), 0, 0, 0, false);
const ESO = [V3(0, 7.18, .1), V3(0, 6.7, 0), V3(.02, 5.8, -.12), V3(.12, 4.9, -.1), V3(.5, 4.32, 0)], esoC = new THREE.CatmullRomCurve3(ESO, false, 'centripetal'), eso = limb(organ(0xe58a86, .55), { seg: 70, side: 12, parent: g1 }); eso.castShadow = false;
const stoPts = f => [V3(1.0, 4.75 + .08 * f, 0), V3(1.12, 4.1, .06), V3(1.08, 3.25 - .1 * f, .16), V3(.62, 2.62 - .22 * f, .22), V3(-.05, 2.62, .16), V3(-.42, 2.8, .08)], stoR = [.42, .56, .52, .42, .24, .15];
const sto = limb(organ(0xe0716f, .24), { seg: 34, side: 22, parent: g1 }), stoIn = limb(M(0xf7dfa4, { roughness: .5, emissive: 0xffd98a, emissiveIntensity: .5 }), { seg: 30, side: 18, parent: g1 }); sto.castShadow = false; sto.renderOrder = 4;
// 小腸：左右にくねくね、折りたたむ
const INT = [V3(-.42, 2.8, .08), V3(-.8, 2.5, 0), V3(-.75, 2.05, 0)]; { let y = 1.95, s = 1; for (let i = 0; i < 6; i++) { const w = 1.0 - Math.abs(i - 2.5) * .07; INT.push(V3(-w * s, y, .1 + .22 * (i % 2)), V3(0, y - .06, .42 - .3 * (i % 2)), V3(w * s, y - .1, .12)); y -= .33; s *= -1; } }
const intC = new THREE.CatmullRomCurve3(INT, false, 'centripetal'), intM = mesh(g1, new THREE.TubeGeometry(intC, 200, .17, 10), organ(0xf0a58e, .62), 0, 0, 0, false);
{ const col = new THREE.CatmullRomCurve3([[-1.3, -.2, 0], [-1.42, .9, 0], [-1.38, 2.15, 0], [-.7, 2.3, .1], [.2, 2.2, .15], [1.1, 2.3, 0], [1.42, 1.6, 0], [1.36, .4, 0], [.8, -.25, 0], [.1, -.3, 0], [0, -.9, 0]].map(p => V3(...p))); mesh(g1, new THREE.TubeGeometry(col, 90, .2, 10), organ(0xc99a78, .22), 0, 0, -.18, false); }
// 横に置く時計と、まだ残っているご飯
const side1 = new THREE.Group(); g1.add(side1); const clk = clock({ r: .82 }); clk.position.set(3.25, 6.0, 0); side1.add(clk);
const tb = new THREE.Group(); tb.position.set(3.25, 2.2, .3); side1.add(tb); mesh(tb, new THREE.CylinderGeometry(1.35, 1.35, .14, 40), M(0xc98f56), 0, -.07, 0); mesh(tb, new THREE.CylinderGeometry(.12, .2, 2.6, 14), M(0x9a6a3c), 0, -1.4, 0); mesh(tb, new THREE.CylinderGeometry(.8, .9, .12, 30), M(0x9a6a3c), 0, -2.7, 0);
const lathe = (pts, seg = 44) => new THREE.LatheGeometry(new THREE.CatmullRomCurve3(pts.map(p => V3(p[0], p[1], 0)), false, 'centripetal').getPoints(26).map(p => new THREE.Vector2(Math.max(0, p.x), p.y)), seg), DS = (c, o = {}) => M(c, { side: THREE.DoubleSide, roughness: .3, ...o });
const bowlG = lathe([[.0, .1], [.34, .08], [.36, 0], [.42, 0], [.42, .1], [.78, .38], [1, .84], [1.03, .9], [.98, .88], [.72, .42], [.36, .17], [0, .15]]);
function heap(p, r, h, n, y, sz = .1) { const o = inst(p, riceGeo(6, 5), riceM, n), q = new THREE.Group(); p.add(q); mesh(q, new THREE.SphereGeometry(1, 28, 12, 0, PI * 2, 0, PI / 2), M(0xfffdf4, { roughness: .6 }), 0, 0, 0).scale.set(r * .97, h * .96, r * .97); q.position.y = y; q.add(o); for (let i = 0; i < n; i++) { const a = i * 2.39996, u = Math.sqrt((i + .5) / n), x = Math.cos(a) * u * r, z = Math.sin(a) * u * r, yy = Math.sqrt(Math.max(0, 1 - u * u)) * h; e4.set(R() * 6, R() * 6, R() * .8 - .4); q4.setFromEuler(e4); m4.compose(V3(x, yy + .01, z), q4, V3(sz, sz * .48, sz * .48)); o.setMatrixAt(i, m4); } return q; }
const tbB = mesh(tb, bowlG, DS(0x2f6f9f), 0, 0, 0); tbB.scale.setScalar(.92); const tbR = heap(tb, .8, .42, 150, .7, .13);
const N1 = 90, bits = inst(g1, riceGeo(6, 5), M(0xfffaea, { roughness: .5, emissive: 0xffdf9a, emissiveIntensity: .12 }), N1, false), BR = [...Array(N1)].map(() => [R() * 2 - 1, R() * 2 - 1, R() * 2 - 1, R()]); bits.renderOrder = 3;
const VAG = new THREE.CatmullRomCurve3([V3(.75, 3.7, -.1), V3(.3, 4.8, -.35), V3(.12, 6, -.4), V3(.05, 7.1, -.3), V3(0, 8.3, -.05)]), sigs = [...Array(12)].map(() => glow(0xffb200, .62, 0, g1, false)), halo = glow(0xffc93a, 3.4, 0, g1, false); halo.position.set(0, 8.45, -1.1); sigs.forEach(s => { s.renderOrder = 8; s.material.depthTest = false; });
const l1 = { food: lab(1, 'ひと口のご飯', [0, 0, 0], { accent: true }), sig: lab(1, 'おなかいっぱいの合図', [0, 0, 0], { accent: true }), sto: lab(1, '胃', [2.05, 3.5, 0]), eso: lab(1, '食道', [-.75, 5.6, 0]), int: lab(1, '小腸', [-1.55, 1.2, 0]), br: lab(1, '脳', [-1.05, 8.9, 0]), left: lab(1, '', [3.25, 3.55, .3]), tr: lab(1, '気管（空気の道）', [1.1, 6.3, .3], { sub: true }), col: lab(1, '大腸', [1.8, .5, 0], { sub: true }) };
const er = new Array(24), jit = (i, r, o) => o.set(BR[i][0] * r, BR[i][1] * r, BR[i][2] * r);
function setEso(us) { for (let i = 0; i < 24; i++) { const u = i / 23; let r = .135; for (const [q, s] of us) { r += .15 * s * Math.exp(-Math.pow((u - q) / .05, 2)) - .05 * s * Math.exp(-Math.pow((u - q + .1) / .05, 2)); } er[i] = r; } eso.set(ESO, er, V3(0, 0, 1)); }
function setSto(fill, t) { const q = .72 + .38 * fill, w = i => 1 + .07 * Math.sin(t * 2.2 - i * 1.3); sto.set(stoPts(fill), stoR.map((r, i) => r * q * w(i))); stoIn.visible = fill > .015; if (stoIn.visible) { const p = stoPts(fill), k = Math.cbrt(fill), top = cl(fill * 1.15); stoIn.set([V3().lerpVectors(p[2], p[0], top * .75), V3().lerpVectors(p[2], p[1], top * .7), p[2], p[3], V3().lerpVectors(p[3], p[4], .7)], [stoR[1], stoR[1], stoR[2], stoR[3], stoR[4] * .8].map((r, i) => r * q * w(i) * .84 * mix(.45, 1, k))); } }
let intPh = 0;
function body(t, dt) {
  const bite = GT.mode === 'bite'; side1.visible = !bite; for (const k in l1) l1[k].show = false;
  if (bite) {
    const b = GT.b, s = GT.stage(b); let c = V3(), r = .16, u; halo.material.opacity = 0; sigs.forEach(x => x.material.opacity = 0);
    if (s === 0) { u = b / .24; c.set(.16 * Math.sin(t * 5) * (u < .85 ? 1 : 0), 7.42 + .05 * Math.sin(t * 9), mix(1.5, .62, sm(0, .25, u))); c.lerp(V3(0, 7.18, .1), sm(.82, 1, u)); r = .19; setEso([]); }
    else if (s === 1) { u = (b - .24) / .18; esoC.getPoint(u, c); r = .14; setEso([[u, 1]]); }
    else { setEso([]); }
    lipR.scale.y = s === 0 ? .7 + .5 * Math.max(0, Math.sin(b / .24 * PI)) : .5;
    const inS = s === 2 ? (b - .42) / .26 : s === 3 ? 1 : 0; setSto(.12 + (s === 2 ? .12 * Math.sin(PI * inS) : 0), t); stoIn.visible = false;
    const bigR = [.45, .36, .26][Math.min(2, Math.floor(inS * 3))];
    for (let i = 0; i < N1; i++) { const g = BR[i]; let z = .075, on = true; if (s < 2) { jit(i, r, p4).add(c); z = s === 0 ? mix(.12, .07, b / .24) : .07; on = s > 0 || b < .08 ? i < 90 : true; }
      else if (s === 2) { const a = t * 1.6 + g[3] * 6.28, q = stoPts(0), w = sm(0, .35, inS); p4.set(1.05 + Math.cos(a) * .3 * g[3], 3.6 + g[1] * .75, .12 + Math.sin(a) * .28 * g[3]); p4.y -= .25 * w; p4.lerp(q[0].clone().lerp(q[1], .4), (1 - w) * .8); p4.lerp(jit(i, .13, wv).add(V3(mix(.4, -.42, g[3]), mix(2.55, 2.8, g[3]), .15)), sm(.72, 1, inS - g[3] * .12)); z = mix(.07, .05, inS); }
      else { const w = (b - .68) / .32, u2 = cl(w * 1.12 - g[3] * .22) ; intC.getPointAt(u2, p4); p4.add(jit(i, .09, wv)); const ab = sm(.25, 1, w * 1.1 - Math.abs(g[0]) * .5); if (ab > 0) p4.add(wv.set(g[0], g[1], .6 + g[2]).multiplyScalar(ab * .5)); z = .05 * (1 - ab * .85); }
      e4.set(g[0] * 3 + t, g[1] * 3, g[2] * 3); q4.setFromEuler(e4); m4.compose(p4, q4, s4.set(z * 1.5, z, z)); bits.setMatrixAt(i, on ? m4 : HIDE); if (i === 0) wv.copy(p4); }
    if (s === 3) { intC.getPointAt(cl((b - .68) / .32 * 1.12 - .11), c); } if (s === 2) c.set(1.05, 3.6 - .2 * sm(0, .35, inS), .1);
    l1.food.at(c.x + (s === 1 ? 1.5 : 0), c.y + (s === 2 ? 1.25 : s === 0 ? -.35 : .15), c.z); l1.food.show = true; l1.food.set(['ひと口のご飯', 'しぼって下へ', 'もんで、どろどろ', '栄養をすいとる'][s]); l1.eso.show = s <= 1; l1.tr.show = s <= 1; l1.sto.show = s >= 1; l1.int.show = s >= 2; l1.col.show = s === 3;
    if (!el.classList.contains('drag') && !REDUCE) { const y = [7.0, 5.9, 4.0, 2.6][s] + (mobile ? .75 : 0), d = VW.body.dist * [.62, .72, .68, .68][s], k = Math.min(1, dt * 1.6); goal.tgt.y += (y - goal.tgt.y) * k; goal.tgt.x += (.15 - goal.tgt.x) * k; goal.dist += (d - goal.dist) * k; }
  } else {
    const m = GT.m, T = GT.T, f = GT.eaten(m, T), S = GT.stomach(m, T), g = GT.sig(m), bol = []; let n = 0;
    for (let i = 0; i < 10; i++) { const t0 = (i + .5) * T / 10 - .8, u = (m - t0) / 1.7; if (u > 0 && u < 1) { bol.push([cl((u - .25) / .75), 1]); const c = u < .25 ? V3(0, 7.4, mix(1.6, .1, u * 4)) : esoC.getPoint((u - .25) / .75, V3()); for (let j = 0; j < 14 && n < 60; j++) { jit(n, .17, p4).add(c); m4.makeScale(.1, .075, .075).setPosition(p4); bits.setMatrixAt(n++, m4); } if (u > .2) l1.food.at(c.x, c.y + .3, c.z); } }
    lipR.scale.y = f < 1 ? .55 + .4 * Math.abs(Math.sin(t * (T < 11 ? 9 : 4))) : .4; setEso(bol); setSto(cl(S), t);
    intPh += dt * .02; const flow = Math.min(N1 - n, Math.round(cl((f - S) * 3.2) * 34)); for (let i = 0; i < flow; i++) { intC.getPointAt((intPh * 2 + i / Math.max(1, flow)) % 1, p4); p4.add(jit(i, .07, wv)); m4.makeScale(.07, .06, .06).setPosition(p4); bits.setMatrixAt(n++, m4); } for (; n < N1; n++) bits.setMatrixAt(n, HIDE);
    clk.userData.set(12, m); const left = 1 - f; tbR.visible = left > .01; tbR.scale.setScalar(Math.cbrt(Math.max(.001, left))); tbR.position.y = mix(.18, .7, Math.cbrt(left)); l1.left.set(left > .01 ? 'のこり' + Math.round(left * 100) + '%' : '完食'); l1.left.show = true;
    sigs.forEach((s, i) => { const u = (t * .32 + i / 12) % 1, on = i < Math.ceil(g * 12) ? 1 : 0; VAG.getPoint(u, s.position); s.material.opacity = on * Math.sin(PI * u) * .95; }); halo.material.opacity = g * (.55 + .12 * Math.sin(t * 4));
    l1.sig.at(-.2, 5.9, 0); l1.sig.show = g > 0; l1.br.show = true; l1.sto.set('胃の中 ' + Math.round(S * 100) + '%'); l1.sto.show = true; l1.int.show = true; l1.eso.show = g <= 0;
  }
  if (bite) l1.sto.set('胃'); bits.instanceMatrix.needsUpdate = true; const g = bite ? 0 : GT.sig(GT.m); br.traverse(o => { if (o.isMesh) { o.material.emissive.set(0xffa800); o.material.emissiveIntensity = g * .55; } });
}

// ================= ③ はしの持ち方（右手。1目もり＝1cm） =================
const g2 = G[2], hand = new THREE.Group(), TILT = .34; g2.add(hand); hand.rotation.z = TILT; const skin2 = M(0xf8cfae, { roughness: .6, emissive: 0xf0b088, emissiveIntensity: .1 }), HALF = 1.32, S2 = Math.atan(HALF / 15);
const stickG = () => { const g = new THREE.CylinderGeometry(.38, .15, 22.5, 16); g.rotateZ(-PI / 2); g.translate(-3.75, 0, 0); return g; };   // 先が−x。原点＝持つ所（先から15cm）
const stickU = new THREE.Group(), stickL = new THREE.Group(); hand.add(stickU, stickL); mesh(stickU, stickG(), M(0xd2442a, { roughness: .3 })); mesh(stickL, stickG(), M(0x2f5f86, { roughness: .3 })); for (const s of [stickU, stickL]) { mesh(s, new THREE.CylinderGeometry(.35, .35, .5, 18), M(0xffc648, { roughness: .3, metalness: .3 })).rotation.z = PI / 2; mesh(s, new THREE.CylinderGeometry(.395, .395, .9, 18), M(0xffe9b8, { roughness: .4 }), 6.9).rotation.z = PI / 2; }
const FG = { // 付け根→先。w＝上のはしと一緒に動く割合
  thumb: { p: [[11, -3.2, -.2], [7.8, -3.4, 2.0], [5.0, -1.7, 2.6], [2.1, .45, 2.35], [-.9, 1.5, .95]], r: [1.6, 1.4, 1.16, .98, .78], w: [0, 0, .08, .5, 1] },
  index: { p: [[6.2, 1.5, -1.45], [2.3, 4.3, -1.15], [-1.0, 3.65, -.35], [-3.7, 1.95, -.02]], r: [1.08, .95, .84, .66], w: [0, .3, .7, 1] },
  middle: { p: [[6.2, .2, -2.6], [1.9, 2.3, -3.5], [-1.5, 1.1, -2.3], [-3.3, .12, -.42]], r: [1.1, .97, .86, .66], w: [0, .2, .4, .55] },
  ring: { p: [[6, -1.3, -3.4], [1.7, -.5, -4.6], [-1.2, -1.6, -2.9], [-2.7, -2.08, -.45]], r: [1.05, .93, .83, .66], w: [0, 0, 0, 0] },
  little: { p: [[5.6, -2.7, -3.9], [2.0, -2.6, -4.7], [-.1, -3.4, -3.2], [-1.2, -3.5, -1.4]], r: [.92, .8, .7, .56], w: [0, 0, 0, 0] } };
for (const k in FG) { FG[k].m = limb(skin2, { seg: 26, side: 16, parent: hand }); const n = FG[k].nail = mesh(hand, new THREE.SphereGeometry(1, 14, 10), M(0xf9dccb, { roughness: .25 }), 0, 0, 0, false); n.scale.set(.5, .16, .42).multiplyScalar(FG[k].r.at(-1) / .66); }
{ const pm = limb(skin2, { seg: 26, side: 26, flat: .42, parent: hand }); pm.set([V3(13.2, -2.6, -1.6), V3(10.8, -2.3, -1.9), V3(8.2, -1.4, -2.3), V3(5.2, -.6, -2.6)], [2.4, 2.9, 3.4, 3.1], V3(0, .6, -.8)); const th = limb(skin2, { seg: 20, side: 18, parent: hand }); th.set([V3(12.4, -2.8, -1.2), V3(9.6, -3.4, .1), V3(7.0, -3.3, 1.9)], [1.8, 1.95, 1.4]); const ar = limb(skin2, { seg: 18, side: 22, flat: .8, parent: hand }); ar.set([V3(11.6, -2.5, -1.7), V3(15.2, -2.8, -1.7), V3(20, -3.2, -1.8)], [2.3, 2.35, 2.7], V3(0, .6, -.8)); const sl = limb(M(0x5b8f7a, { roughness: .9 }), { seg: 14, side: 24, flat: .85, parent: hand }); sl.set([V3(16, -2.8, -1.7), V3(20, -3.2, -1.8), V3(27, -3.8, -1.9)], [3.1, 3.3, 3.6], V3(0, .6, -.8)); }
const plate2 = new THREE.Group(); g2.add(plate2); const TIPW = V3(-15, 0, 0).applyAxisAngle(V3(0, 0, 1), TILT); plate2.position.set(TIPW.x, -8.4, 0); mesh(plate2, lathe([[0, .1], [2.2, .1], [2.3, 0], [2.6, 0], [2.7, .14], [4.4, .62], [4.5, .72], [4.3, .7], [2.6, .28], [0, .24]], 60), DS(0xfdfcf8)); mesh(plate2, new THREE.TorusGeometry(4.35, .08, 8, 60), M(0x2f6f9f), 0, .7, 0).rotation.x = PI / 2;
const desk = mesh(g2, new THREE.CylinderGeometry(24, 24, .4, 72), M(0xd7a468, { roughness: .8 }), -4, -8.62, 0); desk.castShadow = false;
const foods = [0, 1, 2].map(i => { const g = new THREE.Group(); g2.add(g); if (i === 0) { const o = inst(g, riceGeo(8, 6), riceM, 34); for (let k = 0; k < 34; k++) { const a = k * 2.39996, y = 1 - 2 * (k + .5) / 34, r = Math.sqrt(1 - y * y), d = .62; e4.set(R() * 6, R() * 6, R() * 6); q4.setFromEuler(e4); m4.compose(V3(Math.cos(a) * r * d, y * d, Math.sin(a) * r * d), q4, V3(.36, .17, .17)); o.setMatrixAt(k, m4); } mesh(g, new THREE.SphereGeometry(.6, 16, 12), riceM); } if (i === 1) { const b = mesh(g, new THREE.SphereGeometry(.45, 24, 16), M(0x5f9e3a, { roughness: .35 })); b.scale.set(1.2, 1, 1); } if (i === 2) { mesh(g, rbox(3.0, 2.6, 2.2, .5), M(0xf7cb45, { roughness: .55 })); for (let k = 0; k < 3; k++) { const r = mesh(g, new THREE.TorusGeometry(.3 + k * .32, .045, 6, 34), M(0xdf9f2a), 0, 0, 1.1, false); r.scale.x = 1.12; } } return g; });
{ const mk = (x, z, k) => { if (k === 0) { const h = heap(plate2, 1.0, .7, 60, .25, .36); h.position.x = x; h.position.z = z; } if (k === 1) for (let i = 0; i < 3; i++) { const b = mesh(plate2, new THREE.SphereGeometry(.45, 16, 12), M(0x5f9e3a, { roughness: .35 }), x + Math.cos(i * 2.1) * .55, .68, z + Math.sin(i * 2.1) * .55); b.scale.set(1.2, 1, 1); } }; mk(-1.6, -2.1, 0); mk(1.9, -2, 1); }
const swing = new THREE.Group(); swing.position.set(1.5, HALF * 1.1, 0); const arcM = new THREE.MeshBasicMaterial({ color: 0xd2442a, transparent: true, opacity: .28, side: THREE.DoubleSide, depthWrite: false, toneMapped: false }), arcF = new THREE.Mesh(new THREE.BufferGeometry(), arcM); g2.add(arcF);
const l2 = { up: lab(2, '上のはし＝動かす', [0, 0, 0], { accent: true }), lo: lab(2, '下のはし＝動かさない', [0, 0, 0]), hold: lab(2, '金色＝持つ所（先から約3分の2）', [0, 0, 0]), miss: lab(2, 'ずれた！', [0, 0, 0], { accent: true }), th: lab(2, '親指', [0, 0, 0], { sub: true }), ix: lab(2, '人さし指', [0, 0, 0], { sub: true }), md: lab(2, '中指', [0, 0, 0], { sub: true }), rg: lab(2, '薬指でささえる', [0, 0, 0], { sub: true }) };
const PIV = V3(1.2, HALF * 1.08, 0), Z = V3(0, 0, 1), rotP = (p, a, o) => o.copy(p).sub(PIV).applyAxisAngle(Z, a).add(PIV);
let fallV = 0, fallY = 0, wob = 0;
function hashi(t, dt) {
  const q = GT.q, F = GT.FOOD[GT.food][1], need = GT.deg(GT.food) * PI / 180 * (16.2 ? 15 / 16.2 : 1), op = need + .1, lowm = GT.low;
  // 0-.16 下りる(開) .16-.3 つまむ .3-.46 持ち上げ .46-.66 そのまま .66-.8 下ろす .8-.88 開く .88-1 上がる
  const dn = q < .16 ? sm(0, .16, q) : q < .3 ? 1 : q < .46 ? 1 - sm(.3, .46, q) : q < .66 ? 0 : q < .8 ? sm(.66, .8, q) : q < .88 ? 1 : 1 - sm(.88, 1, q), close = q < .16 ? 0 : q < .3 ? sm(.17, .29, q) : q < .8 ? 1 : 1 - sm(.8, .87, q);
  const lift = GT.view === 'self' ? 3.2 : 3.6, FY = -8.4 + .28 + F / 2, yb = FY - TIPW.y; hand.position.y = yb + lift * (1 - dn);
  const hold2 = lowm ? close : 0, a = -(op + (need - op) * close) + (lowm ? -.05 * hold2 + .035 * Math.sin(t * 7) * close : 0), b = lowm ? .1 * Math.sin(close * PI * .5) * -1 + .06 * Math.sin(t * 5) * close : 0;
  // はしの向き：閉じると先が合う。aは上のはしの開き（先が上へ＝−）
  stickU.position.copy(rotP(V3(0, HALF, 0), a, p4)); stickU.rotation.z = S2 + a; stickL.position.set(0, -HALF, 0); stickL.rotation.z = -S2 - b;
  // 食べ物の真ん中に合うように、少し手を下げる（つまむ物の半分ぶん）
  hand.position.y -= F / 2 * Math.cos(TILT);
  for (const k in FG) { const f = FG[k], pts = f.p.map((p, i) => { const o = V3(...p); return f.w[i] ? o.lerp(rotP(o, a, V3()), f.w[i]) : o; }); f.m.set(pts, f.r, k === 'thumb' ? V3(0, .3, 1) : V3(0, 1, 0)); const n3 = pts.length - 1, e = pts[n3], d = pts[n3].clone().sub(pts[n3 - 1]).normalize(), up = (k === 'thumb' ? V3(.1, .55, 1) : k === 'index' ? V3(0, 1, .1) : V3(-.35, .55, -.75)); up.addScaledVector(d, -up.dot(d)).normalize(); f.nail.position.copy(e).addScaledVector(d, -.55 * f.r[n3]).addScaledVector(up, f.r[n3] * .86); m4.makeBasis(d, up, V3().crossVectors(d, up)); f.nail.quaternion.setFromRotationMatrix(m4); f.tip = e; }
  hand.updateMatrixWorld(true);
  const food = foods[GT.food]; foods.forEach((x, i) => x.visible = i === GT.food); const held = q >= .29 && q < .81; wv.set(-14.9, F / 2, 0); hand.localToWorld(wv);
  if (!held) { food.position.set(TIPW.x, FY, 0); food.rotation.set(0, 0, 0); fallV = 0; fallY = 0; } else if (lowm && q > .37) { fallV -= 40 * dt; fallY = Math.max(FY - wv.y, fallY + fallV * dt); food.position.set(TIPW.x + Math.min(1, -fallY * .3), Math.max(FY, wv.y + fallY), Math.min(.8, -fallY * .2)); food.rotation.set(0, 0, Math.max(-1.2, fallY * .4)); } else { food.position.copy(wv); food.rotation.z = 0; }
  // 上のはしが動く範囲（おうぎ形）
  { const n = 14, P = [], c = hand.localToWorld(PIV.clone()); for (let i = 0; i < n; i++) { const f2 = u => hand.localToWorld(rotP(V3(-15, 0, 0), -need * 0 - op * u, V3())); const p0 = f2(i / n), p1 = f2((i + 1) / n), z = -.45; P.push(c.x, c.y, z, p0.x, p0.y, z, p1.x, p1.y, z); } arcF.geometry.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); arcF.geometry.attributes.position.needsUpdate = true; arcF.geometry.computeBoundingSphere(); }
  const W = (o, x, y, z) => { p4.set(x, y, z); o.localToWorld(p4); return p4; };
  let p = W(stickU, -8.5, .5, 0); l2.up.at(p.x, p.y + .4, p.z); p = W(stickL, -7.5, -.4, 0); l2.lo.at(p.x, p.y - 1.9, p.z); l2.lo.set(lowm ? '下のはしも動く' : '下のはし＝動かさない'); p = W(stickU, 0, .5, 0); l2.hold.at(p.x + .5, p.y + (GT.view === 'side' ? 5.0 : 3.9), p.z); l2.miss.at(food.position.x, food.position.y + F / 2 + 1, 0);
  l2.up.show = l2.lo.show = l2.hold.show = true; l2.miss.show = lowm && q > .38 && q < .82; const tp = (l, f, dx, dy) => { p4.copy(f.tip); hand.localToWorld(p4); l.at(p4.x + dx, p4.y + dy, p4.z); l.show = GT.view === 'side'; }; tp(l2.th, FG.thumb, 3.6, -.9); tp(l2.ix, FG.index, .2, 2.6); tp(l2.md, FG.middle, 0, 0); l2.md.show = false; tp(l2.rg, FG.ring, 2, -1.9);
}

// ================= ④ お膳 =================
const g3 = G[3], woodT = (a, b) => tex(512, 256, (g, w, h) => { g.fillStyle = a; g.fillRect(0, 0, w, h); for (let i = 0; i < 70; i++) { const y = R() * h; g.strokeStyle = b; g.globalAlpha = .08 + R() * .16; g.lineWidth = .6 + R() * 2; g.beginPath(); g.moveTo(0, y); g.bezierCurveTo(w * .3, y + R() * 12 - 6, w * .7, y + R() * 12 - 6, w, y); g.stroke(); } });
{ const t = mesh(g3, new THREE.BoxGeometry(34, .3, 26), M(0xffffff, { map: woodT('#dcae74', '#8a5a2a'), roughness: .75 }), 0, -.45, -2); t.castShadow = false; const tr = new THREE.Group(); g3.add(tr); mesh(tr, rbox(11.2, .3, 7.8, .14), M(0x5a1d16, { roughness: .28 }), 0, -.14, .35); for (const [w, d, x, z] of [[11.2, .3, 0, 4.1], [11.2, .3, 0, -3.4], [.3, 7.8, 5.45, .35], [.3, 7.8, -5.45, .35]]) mesh(tr, rbox(w, .5, d, .13), M(0x7a2a1f, { roughness: .28 }), x, .1, z); }
const items = [], add3 = (name, x, z, from, build) => { const g = new THREE.Group(), f = new THREE.Group(); g.add(f); g3.add(g); const o = { name, g, f, to: V3(x, .02, z), from: V3(...from), top: 1.2 }; build(g, f, o); items.push(o); return o; };
const VEG = (f, r, n, cs, s, y) => { for (let i = 0; i < n; i++) { const a = i * 2.39996, u = Math.sqrt((i + .3) / n) * r, m = mesh(f, i % 3 === 0 ? new THREE.CylinderGeometry(s, s, s * .8, 16) : i % 3 === 1 ? rbox(s * 1.6, s * 1.2, s * 1.4, .06) : new THREE.IcosahedronGeometry(s * .9, 1), M(cs[i % cs.length], { roughness: .5 }), Math.cos(a) * u, y + (1 - u / r) * .28, Math.sin(a) * u); m.rotation.set(R() * 1.2, R() * 6, R() * 1.2); } };
const I = {
  rice: add3('ご飯', -3.0, 2.0, [-5, 5, 9], (g, f, o) => { mesh(g, bowlG, DS(0x3a76a8)).scale.set(1.35, 1.3, 1.35); const h = heap(f, 1.2, .62, 230, 0, .16); f.position.y = .98; o.top = 2.0; }),
  soup: add3('汁物', 3.0, 2.0, [7, 5, 8], (g, f, o) => { mesh(g, bowlG, DS(0x3a1512)).scale.set(1.32, 1.2, 1.32); mesh(g, bowlG, DS(0xb5301f)).scale.set(1.27, 1.21, 1.27); mesh(f, new THREE.CylinderGeometry(1.2, 1.12, .06, 40), M(0xc98a45, { roughness: .15 })); for (let i = 0; i < 5; i++) mesh(f, rbox(.34, .16, .34, .04), M(0xfffaf0), Math.cos(i * 2.4) * .62, .06, Math.sin(i * 2.4) * .55).rotation.y = i; for (let i = 0; i < 12; i++) mesh(f, new THREE.TorusGeometry(.07, .025, 6, 12), M(0x4f9a45), Math.cos(i * 1.9) * .9 * R(), .05, Math.sin(i * 1.9) * .9 * R()).rotation.x = PI / 2; f.position.y = .86; o.top = 1.75; }),
  main: add3('主菜（魚・肉など）', 2.85, -1.6, [8, 4, -7], (g, f, o) => { mesh(g, rbox(4.1, .16, 2.4, .08), M(0xe8eef0, { roughness: .25 }), 0, .12, 0); for (const z of [-1.1, 1.1]) mesh(g, rbox(4.1, .16, .2, .08), M(0x9fb6c0, { roughness: .3 }), 0, .24, z); const s = new THREE.Shape(); s.moveTo(-1.45, -.45); s.quadraticCurveTo(-.2, -.85, 1.35, -.5); s.quadraticCurveTo(1.7, 0, 1.3, .5); s.quadraticCurveTo(-.2, .72, -1.45, .4); s.closePath(); const G0 = new THREE.ExtrudeGeometry(s, { depth: .34, bevelEnabled: true, bevelSize: .1, bevelThickness: .1, bevelSegments: 3 }); G0.rotateX(-PI / 2); mesh(f, G0, M(0xf08a5a, { roughness: .5 }), 0, .1, 0); for (let i = 0; i < 6; i++) { const q = mesh(f, new THREE.CapsuleGeometry(.03, .7, 3, 8), M(0xffd2b0), -1 + i * .42, .55, 0); q.rotation.set(PI / 2, 0, .35); } mesh(f, new THREE.CapsuleGeometry(.09, 2.5, 4, 10), M(0x6f7a80, { roughness: .3 }), 0, .4, -.62).rotation.z = PI / 2; mesh(g, new THREE.SphereGeometry(.34, 18, 12), M(0xfdfbf2), -1.55, .42, .7); mesh(g, new THREE.CylinderGeometry(.4, .4, .12, 20, 1, false, 0, PI), M(0xf7d23e), 1.6, .4, .75).rotation.x = .9; f.position.y = .2; o.top = 1.25; }),
  side: add3('副菜（野菜など）', -2.95, -1.6, [-8, 5, -6], (g, f, o) => { mesh(g, bowlG, DS(0x7d8f5a)).scale.set(1.4, .92, 1.4); VEG(f, .95, 15, [0xe87a2e, 0xb98a55, 0x5f9e3a, 0xf2e2b8], .3, 0); f.position.y = .55; o.top = 1.5; }),
  small: add3('小ばち', 0, -.05, [0, 7, 7], (g, f, o) => { mesh(g, bowlG, DS(0xf4efe2)).scale.set(.86, .7, .86); for (let i = 0; i < 26; i++) { const c = mesh(f, new THREE.CapsuleGeometry(.055, .5, 3, 7), M([0x2f7d3a, 0x4f9a45, 0x7fb85a][i % 3]), (R() - .5) * .85, .08 + R() * .22, (R() - .5) * .7); c.rotation.set(R() * .5, R() * 6, PI / 2 + R() * .5 - .25); } f.position.y = .42; o.top = 1.1; }),
  hashi: add3('はし（先は左）', 0, 3.55, [-9, 3, 4], (g, f, o) => { const s = new THREE.CylinderGeometry(.045, .1, 6.6, 12); for (const z of [-.11, .13]) { const m = mesh(g, s, M(0xb5301f, { roughness: .3 }), 0, .3, z); m.rotation.z = PI / 2; } mesh(g, rbox(.35, .18, .75, .08), M(0x3a76a8, { roughness: .3 }), -2.6, .14, 0); o.top = .5; }) };
const steam = [...Array(10)].map(() => glow(0xffffff, 1.2, 0, g3, false));
const bars = new THREE.Group(); g3.add(bars); const BAR = [[-2.75, 100, 0x4f9a55, '野菜から 約100'], [2.75, 128, 0xe07a34, 'ご飯から 約128']].map(([x, val, c, t]) => { const b = mesh(bars, rbox(1.7, 1, 1.0, .08), M(c, { roughness: .4 }), x, 0, -5.6); mesh(bars, rbox(2.1, .16, 1.4, .06), M(0xf4ead6), x, -.2, -5.6); return { b, val, x, l: lab(3, t, [x, 0, -5.6], { accent: true }) }; });
for (const k in I) I[k].l = lab(3, I[k].name, [0, 0, 0], {}); I.main.l.sh = '主菜'; I.side.l.sh = '副菜'; I.hashi.l.sh = 'はし';
const SEQ = [[], [['side', 'small'], ['main'], ['rice']], [['rice'], ['main'], ['side', 'small']]];
function zen(t, dt) {
  const od = GT.ord, st = GT.st; bars.visible = od > 0; let i = 0; const N = ['①', '②', '③'];
  for (const k in I) { const o = I[k], u = cl(GT.a * 1.9 - i * .17), e = ease.io(u); o.g.position.lerpVectors(o.from, o.to, e); o.g.position.y += Math.sin(PI * e) * 1.6 + (1 - e) * .5; o.g.rotation.y = (1 - e) * 2.2; o.g.visible = GT.a > .0 || REDUCE; let lift = 0, eat = 0, txt = o.name; if (od) { const s = SEQ[od].findIndex(a => a.includes(k)); if (s >= 0) { const w = st - s; lift = sm(0, .18, w) * (1 - sm(.82, 1, w)); eat = sm(.2, .85, w); txt = N[s] + ' ' + (s === 1 ? '魚' : k === 'rice' ? 'ご飯' : '野菜'); } } o.g.position.y += lift * .75; o.f.scale.setScalar(Math.max(.001, 1 - eat)); o.f.visible = eat < .97; o.l.at(o.g.position.x, o.g.position.y + o.top + .1, o.g.position.z); if (mobile && !od && o.l.sh) txt = o.l.sh; o.l.set(txt); o.l.el.classList.toggle('acc', od > 0 && lift > .3); o.l.show = u > .92 && (!od || (k !== 'soup' && k !== 'hashi' && k !== 'small')); i++; }
  steam.forEach((s, j) => { const u = (t * .22 + j / 10) % 1, o = j % 2 ? I.rice : I.soup; s.position.set(o.g.position.x + Math.sin(j * 3 + t * .7) * .3, o.g.position.y + 1.3 + u * 2, o.g.position.z + Math.cos(j * 5) * .3); s.scale.setScalar(.8 + u * 1.2); s.material.opacity = GT.a > .95 ? .2 * Math.sin(PI * u) : 0; });
  if (od) BAR.forEach((b, j) => { const me = j === od - 1, h = b.val / 128 * 4.3 * (me ? ease.out(cl(st / 3)) : 1); b.b.scale.y = Math.max(.02, h); b.b.position.y = -.12 + h / 2; b.l.at(b.x, h + .3, -5.6); b.l.show = me ? st > 2.6 : true; b.b.material.opacity = me ? 1 : .55; b.b.material.transparent = !me; }); else BAR.forEach(b => b.l.show = false);
}

// ================= 場面の切りかえ・名札・毎コマ =================
const RUN = [mouth, body, hashi, zen], VKEY = () => GT.tab === 0 ? 'mouth' : GT.tab === 1 ? 'body' : GT.tab === 2 ? GT.view : GT.ord ? 'order' : 'tray'; let mode = 0, intro = 0;
function show(i) { mode = i; G.forEach((g, j) => g.visible = j === i); L.forEach((a, j) => { if (j !== i) a.forEach(l => l.show = false); }); lens.visible = i === 0; LIT[i](); }
const snap = (o, f) => { cam.tgt.set(...o.tgt); cam.dist = o.dist; cam.th = o.th; cam.ph = o.ph; goal.tgt.set(...o.tgt); goal.dist = o.dist; goal.th = o.th; goal.ph = o.ph; if (f && !REDUCE) { cam.dist = o.dist * f[0]; cam.th = o.th + f[1]; cam.ph = o.ph + f[2]; } };
const FROM = { mouth: [.72, -.5, .1], body: [1.25, -.7, .1], side: [.8, .5, .2], tray: [1.2, -.6, -.45], order: [1.1, -.3, 0] };
const flash = $('gtFlash');
GT.on(e => {
  if (e === 'tab') { GT.busy = true; A.run(REDUCE ? .01 : .26, k => { flash.style.opacity = k; }, { e: ease.in, done: () => { show(GT.tab); snap(VW[VKEY()], FROM[VKEY()]); GT.busy = false; A.run(REDUCE ? .01 : .4, k => { flash.style.opacity = 1 - k; }, { e: ease.out }); } }); }
  if (e === 'view' || e === 'ord' || (e === 'mode' && GT.mode !== 'bite') || e === 'T') v.setView(VKEY());
});
const PRI = [l0.lens, l0.rice, l0.saliva, l0.mol, l0.fr, l0.ton, l1.sig, l1.food, l1.left, l1.sto, l1.br, l1.int, l1.eso, l1.tr, l1.col, l2.miss, l2.up, l2.lo, l2.hold, l2.rg, l2.th, l2.ix, l2.md, ...BAR.map(b => b.l), I.rice.l, I.soup.l, I.main.l, I.side.l, I.small.l, I.hashi.l], hudE = $('gtHud'), goE = $('gtGo'), zE = el.querySelector('.zoom'), SZ = new Map();
function layout() {
  const w = el.clientWidth, h = el.clientHeight, bx = [[hudE.offsetLeft, hudE.offsetTop, hudE.offsetWidth, hudE.offsetHeight], [goE.offsetLeft - goE.offsetWidth / 2, goE.offsetTop, goE.offsetWidth, goE.offsetHeight], [zE.offsetLeft, zE.offsetTop, zE.offsetWidth, zE.offsetHeight]]; camera.updateMatrixWorld(); if (lens.visible) { const hh = Math.tan(17.5 * PI / 180) * 6, q = h / 2 / hh, R0 = lens.scale.x * 1.08 * q; bx.push([w / 2 + lens.position.x * q - R0, h / 2 - lens.position.y * q - R0, R0 * 2, R0 * 2]); }
  for (const l of PRI) { if (!l.show || (mobile && l.el.classList.contains('sub'))) continue; wv.copy(l.p).project(camera); if (wv.z > 1 || Math.abs(wv.x) > .97 || Math.abs(wv.y) > .97) continue; const tx = l.el.textContent; let z = SZ.get(l.el); if (!z || z[2] !== tx) { l.el.style.display = ''; z = [l.el.offsetWidth, l.el.offsetHeight, tx]; SZ.set(l.el, z); }
    const x0 = (wv.x + 1) / 2 * w - z[0] / 2, y0 = (1 - wv.y) / 2 * h - z[1] * 1.1, x = Math.max(6, Math.min(w - z[0] - 6, x0)); let ok = false;
    for (const o of [0, 1, -1, 2, -2, 3]) { const y = y0 + o * (z[1] + 5); if (y < 4 || y + z[1] > h - 4) continue; if (bx.some(q => x < q[0] + q[2] + 4 && x + z[0] + 4 > q[0] && y < q[1] + q[3] + 3 && y + z[1] + 3 > q[1])) continue; bx.push([x, y, z[0], z[1]]); l.el.style.marginLeft = (x - x0).toFixed(1) + 'px'; l.el.style.marginTop = (y - y0).toFixed(1) + 'px'; ok = true; break; } if (!ok) l.show = false; }
}
show(GT.tab); snap(VW[VKEY()]);
v.onFrame((t, dt) => {
  if (intro < 1 && mode === 0) { intro = Math.min(1, intro + dt / 3.4); const O = VW.mouth; if (!REDUCE && !el.classList.contains('drag')) { const k = ease.io(intro); cam.dist = goal.dist = mix(O.dist * 1.35, O.dist, k); cam.th = goal.th = mix(.12, O.th, k); cam.ph = goal.ph = mix(.02, O.ph, k); } else intro = 1; }
  GT.tick(dt); RUN[mode](t, dt); layout();
});
GT.ready = true;
window.__t = Object.assign(window.__t || {}, { v, mode: () => mode, tri: () => renderer.info.render.triangles, calls: () => renderer.info.render.calls });
