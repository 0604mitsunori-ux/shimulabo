// 歯医者さん3D：解説の3D図解（①歯のつくりを分ける ②溶けるともどる ③青い光で固まる樹脂）
import { THREE, figure, mat } from '../../assets/three/fig3d.js';
import { arrow } from '../../assets/three/anim3d.js';
import * as TT from './teeth.js';
const cl = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x)), mix = (a, b, k) => a + (b - a) * k, sm = (a, b, x) => { const k = cl((x - a) / (b - a)); return k * k * (3 - 2 * k); }, V = (x, y, z) => new THREE.Vector3(x, y, z);
let sd = 41; const R = () => { sd = (sd * 16807) % 2147483647; return sd / 2147483647; };
const M4 = new THREE.Matrix4(), Q = new THREE.Quaternion(), C = new THREE.Color(), O = V(0, 0, 0), S1 = V(1, 1, 1), E3 = new THREE.Euler();
const add = (p, g, m, x = 0, y = 0, z = 0, sh = true) => { const o = new THREE.Mesh(g, m); o.position.set(x, y, z); o.castShadow = o.receiveShadow = sh; p.add(o); return o; };
const flat = (c, o = {}) => new THREE.MeshBasicMaterial({ color: c, toneMapped: false, ...o }), phy = (c, r, o = {}) => new THREE.MeshPhysicalMaterial({ color: c, roughness: r, clearcoat: .6, clearcoatRoughness: .2, ...o });
const setCtl = (s, id, v, tx) => { s.v[id] = v; const e = s.box.querySelector('input'); if (e) { e.value = v; e.closest('.fig3d-ctl').querySelector('b').textContent = tx; } };
const inst = (g, m, n, p) => { const o = new THREE.InstancedMesh(g, m, n); o.frustumCulled = false; o.castShadow = true; p.add(o); return o; };

// ① 歯を層ごとに分ける
const S = TT.SPEC.M1, CY = .27, hit = (f, dx, dy, dz) => { let a = 0, b = 1.3; for (let k = 0; k < 14; k++) { const m = (a + b) / 2; f(dx * m, CY + dy * m, dz * m) < 0 ? a = m : b = m; } return (a + b) / 2; };
const geo = (P, I) => { const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setIndex(I); g.computeVertexNormals(); return g; };
const oF = (x, y, z) => TT.smax(y - TT.top(S, x, z), TT.side(S, x, z, y), .085), iF = (x, y, z) => TT.denF(S, x, y, z) - .004;
function shell() {   // エナメル質：手前を切り取った、中が空のぼうし
  const nu = 96, nv = 40, a0 = 1.72, a1 = Math.PI * 2 + .42, P = [], I = [], Pi = [], Ii = [], Pc = [], Ic = []; const col = (a, F, out) => { const L = []; let lo = .6, hi = 2.6; for (let k = 0; k < 14; k++) { const m = (lo + hi) / 2, d = [Math.sin(m) * Math.cos(a), Math.cos(m), Math.sin(m) * Math.sin(a)], r = hit(oF, ...d); CY + d[1] * r > .0 ? lo = m : hi = m; } for (let j = 0; j <= nv; j++) { const f = lo * j / nv, d = [Math.sin(f) * Math.cos(a), Math.cos(f), Math.sin(f) * Math.sin(a)], ro = hit(oF, ...d), r = out ? ro : Math.min(ro - .004, hit(iF, ...d)); L.push([d[0] * r, CY + d[1] * r, d[2] * r]); } return L; };
  let oc = [], ic = []; for (let i = 0; i <= nu; i++) { const a = mix(a0, a1, i / nu), A = col(a, oF, 1), B = col(a, iF, 0); if (i === 0 || i === nu) { oc.push(A); ic.push(B); } A.forEach(p => P.push(...p)); B.forEach(p => Pi.push(...p)); }
  const w = nv + 1; for (let i = 0; i < nu; i++) for (let j = 0; j < nv; j++) { const a = i * w + j, b = a + w; I.push(a, b, a + 1, b, b + 1, a + 1); Ii.push(a, a + 1, b, b, a + 1, b + 1); }
  [0, 1].forEach(e => { const o = Pc.length / 3; for (let j = 0; j <= nv; j++) Pc.push(...oc[e][j], ...ic[e][j]); for (let j = 0; j < nv; j++) { const a = o + j * 2; Ic.push(a, a + 1, a + 2, a + 1, a + 3, a + 2); } }); return [geo(P, I), geo(Pi, Ii), geo(Pc, Ic)];
}
function dentin() { const nu = 72, nv = 44, P = [], I = []; for (let j = 0; j <= nv; j++) for (let i = 0; i <= nu; i++) { const f = Math.PI * j / nv, a = Math.PI * 2 * i / nu, d = [Math.sin(f) * Math.cos(a), Math.cos(f), Math.sin(f) * Math.sin(a)], r = hit((x, y, z) => TT.denF(S, x, y, z), ...d); P.push(d[0] * r, CY + d[1] * r, d[2] * r); } const w = nu + 1; for (let j = 0; j < nv; j++) for (let i = 0; i < nu; i++) { const a = j * w + i, b = a + w; I.push(a, a + 1, b, b, a + 1, b + 1); } return geo(P, I); }
figure('fig3d-1', {
  bg: 0xeef7f7, size: 7, fov: 28, hemi: 1.7, sunI: 1.7, cam: { tgt: [0, 3.05, 0], dist: 16.6, th: .42, ph: .17 }, auto: 7,
  steps: [{ b: '①もとの歯', note: '白いエナメル質は、厚みが見えるように手前を切ってあります。根は、あごの骨にうまっています。' }, { b: '②分けてみる', note: 'エナメル質は、歯の頭をおおうぼうしのような形です。その下に、黄色っぽい象牙質があります。' }, { b: '③神経をとり出す', note: 'まん中の部屋に、神経と血管が通っています。根の先の小さな穴から、あごの骨の中へつながります。' }],
  ctl: [{ id: 'k', label: '分ける', min: 0, max: 100, step: 1, val: 0, fmt: v => v + '%' }],
  build(s) {
    const g = s.scene, K = 2.05, en = new THREE.Group(), de = new THREE.Group(), pu = new THREE.Group(), b0 = 3.55; for (const o of [en, de, pu]) { o.scale.setScalar(K); g.add(o); }
    const wm = phy(0xfbf8f0, .22, { clearcoat: 1, side: THREE.DoubleSide }), im = mat(0xf1e6cf, { roughness: .5, side: THREE.DoubleSide }), [a, b, c] = shell(); add(en, a, wm); add(en, b, im); add(en, c, mat(0xfffdf6, { roughness: .4, side: THREE.DoubleSide }));
    const dm = phy(0xe9c983, .5, { clearcoat: .25 }); add(de, dentin(), dm); add(de, TT.rootGeo(S, 40, 34), phy(0xe3c58d, .55, { clearcoat: .2 }));
    const pm = phy(0xd8394a, .35), cur = (pts, r, m) => add(pu, new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts.map(p => V(...p))), 40, r, 14), m); const ch = add(pu, new THREE.SphereGeometry(1, 40, 28), pm, 0, -.02, 0); ch.scale.set(.29, .13, .21); for (const q of S.cu) add(pu, new THREE.SphereGeometry(1, 20, 16), pm, q[0] * .66, .06, q[1] * .62).scale.set(.062, .16, .062);
    const VC = [0xf2c230, 0x3b6fd6, 0xff6a5a]; for (const r of S.rt) { const f = (u, o) => [r[0] * .86 + r[1] * u * u * 1.6 + o * .5, -u * r[4], o]; cur([[r[0] * .5, -.02, 0], f(.2, 0), f(.5, 0), f(.8, 0), f(1.0, 0)], .052, pm); [-1, 0, 1].forEach((o, i) => cur([[r[0] * .3, .05, .16 + o * .02], [r[0] * .8, -.05, .15 + o * .03], [f(.35, 0)[0] + o * .03, -.35 * r[4], .06], [f(.7, 0)[0] + o * .025, -.7 * r[4], .055], [f(1, 0)[0] + o * .018, -1.03 * r[4], .02], [f(1, 0)[0] + o * .03, -1.24 * r[4], 0]], .013, mat(VC[i], { roughness: .4 }))); }
    const bone = add(g, new THREE.BoxGeometry(4.6, 2.75, 2.7), new THREE.MeshPhysicalMaterial({ color: 0xead7b4, transparent: true, opacity: .42, roughness: .7, depthWrite: false }), 0, 1.40, 0, false), gum = add(g, new THREE.BoxGeometry(4.6, .82, 2.7), new THREE.MeshPhysicalMaterial({ color: 0xe8727c, transparent: true, opacity: .62, roughness: .3, clearcoat: .8, depthWrite: false }), 0, 3.19, 0, false); bone.renderOrder = 3; gum.renderOrder = 4; add(g, new THREE.BoxGeometry(5.4, .12, 3.4), mat(0xc9dcdc, { roughness: .8 }), 0, -.04, 0);
    const bub = inst(new THREE.SphereGeometry(.07, 10, 8), mat(0xdcb894, { roughness: .8 }), 110, g); for (let i = 0; i < 110; i++) { const x = (R() - .5) * 4.4, y = .15 + R() * 2.4, z = (R() - .5) * 2.5, k = .6 + R() * 1.1; bub.setMatrixAt(i, M4.compose(O.set(x, y, z), Q.identity(), S1.set(k * 1.3, k * .8, k))); }
    const L1 = s.label('エナメル質', [.36, .62, .30], { obj: en, acc: true, pri: 3 }), L2 = s.label('象牙質', [-.36, .30, .30], { obj: de, pri: 3 }), L3 = s.label('神経と血管（歯髄）', [0, .05, .22], { obj: pu, dk: true, pri: 4 }); s.label('歯ぐき', [2.0, 3.25, 1.4]); s.label('あごの骨', [2.0, 1.1, 1.4]);
    let k = 0; s.onStep = i => setCtl(s, 'k', [0, 55, 100][i], [0, 55, 100][i] + '%');
    return (T, dt) => { k += (s.v.k / 100 - k) * (1 - Math.exp(-3 * (dt || .1))); const u = sm(0, .55, k), w = sm(.5, 1, k); de.position.set(-1.35 * w, b0 + .85 * u - .1 * w, 0); en.position.set(-1.35 * w, b0 + 1.85 * u, 0); pu.position.set(1.5 * w, b0 + .85 * u + .1 * w, .9 * w); pu.rotation.y = w * .5 * Math.sin((T || 0) * .8); L3.show = w > .3; L2.show = u > .3; bone.material.opacity = mix(.50, .36, u); };
  }
});

// ② 溶けるのと、もどるの綱引き
figure('fig3d-2', {
  bg: 0xeaf3fb, size: 7, fov: 30, hemi: 1.6, sunI: 1.6, cam: { tgt: [0, 1.62, 0], dist: 11.6, th: .34, ph: .24 }, auto: 8,
  steps: [{ b: '①ふだん', note: '歯の表面は、六角形の柱のような小さな結晶がぎっしりならんでいます。すきまがないので、透明感があります。' }, { b: '②酸で溶ける', note: '細菌が酸（赤い粒）を出すと、結晶からカルシウムなど（青い粒）が出ていきます。表面が、すかすかになります。' }, { b: '③もどる', note: '酸がへると、だ液の中のカルシウムなどが、歯にもどってきます。フッ化物は、これを助けます。' }],
  ctl: [{ id: 'a', label: '酸の強さ', min: 0, max: 100, step: 5, val: 10, fmt: v => v < 25 ? 'よわい' : v < 60 ? '中くらい' : 'つよい' }],
  build(s) {
    const g = s.scene, HX = [], NX = 13, NZ = 7, r = .245; for (let i = 0; i < NX; i++) for (let j = 0; j < NZ; j++) HX.push({ x: (i - (NX - 1) / 2) * r * 1.76 + (j % 2 ? r * .88 : 0), z: (j - (NZ - 1) / 2) * r * 1.53, n: R(), h: 1.55 + R() * .1 });
    const cm = new THREE.MeshPhysicalMaterial({ color: 0xf4f7fb, roughness: .22, clearcoat: 1, flatShading: true, emissive: 0xdfe9f5, emissiveIntensity: .16 }), cy = inst(new THREE.CylinderGeometry(r * .985, r * .985, 1, 6).translate(0, .5, 0), cm, HX.length, g); cy.receiveShadow = true; add(g, new THREE.BoxGeometry(6.4, .25, 3.1), mat(0xe6cfa0, { roughness: .8 }), .1, -.13, 0);
    const wt = add(g, new THREE.BoxGeometry(6.3, 1.75, 2.95), new THREE.MeshPhysicalMaterial({ color: 0xa8d8ee, transparent: true, opacity: .20, roughness: .1, depthWrite: false }), .1, 2.55, 0, false); wt.renderOrder = 5;
    const BG = new THREE.CapsuleGeometry(.12, .24, 6, 14), bm = phy(0x8fbf5a, .5), BT = Array.from({ length: 13 }, (_, i) => { const o = add(g, BG, bm, (R() - .5) * 5.4, 1.86 + R() * .12, (R() - .5) * 2.3); o.rotation.set(R() * .6 + 1.4, R() * 6, 0); o.scale.setScalar(.01); return o; });
    const N = 90, ac = inst(new THREE.SphereGeometry(.06, 12, 9), flat(0xf0503a), N, g), ca = inst(new THREE.SphereGeometry(.072, 12, 9), flat(0x2f7fe0), N, g), P = Array.from({ length: N }, () => ({ x: (R() - .5) * 5.6, z: (R() - .5) * 2.4, k: R(), w: R() * 6 })), D = Array.from({ length: N }, () => ({ x: (R() - .5) * 5.6, z: (R() - .5) * 2.4, k: R(), w: R() * 6 }));
    s.label('だ液', [2.6, 3.1, 1.2]); const lb = s.label('細菌', [0, .2, 0], { obj: BT[2] }), la = s.label('酸', [-1.7, 2.45, 1.1], { dk: true, pri: 2 }), lc = s.label('カルシウムなど', [.9, 2.75, 1.2], { acc: true, pri: 3 }); s.label('エナメル質の結晶', [-1.5, .55, 1.45], { pri: 1 });
    let a = .1, m = 1; s.onStep = i => setCtl(s, 'a', [10, 90, 0][i], ['よわい', 'つよい', 'よわい'][i]);
    return (T, dt) => {
      const d = dt || .1; a += (s.v.a / 100 - a) * (1 - Math.exp(-2.6 * d)); const tg = a > .22 ? 1 - .8 * sm(.2, 1, a) : 1, go = tg - m; m += cl(go, -.115 * d, .125 * d); const dir = go < -.02 ? 1 : go > .02 ? -1 : 0;
      HX.forEach((h, i) => { const q = cl((1 - m) * 1.7 - h.n * .55) * (1 - .35 * Math.pow(Math.abs(h.x) / 3.1, 2)), w = 1 - .42 * q; cy.setMatrixAt(i, M4.compose(O.set(h.x, 0, h.z), Q.identity(), S1.set(w, h.h * (1 - .62 * q), w))); cy.setColorAt(i, C.set(0xf6f9fd).lerp(new THREE.Color(0xd9b98c), q * .8)); }); cy.instanceMatrix.needsUpdate = true; cy.instanceColor.needsUpdate = true;
      BT.forEach((o, i) => o.scale.setScalar(mix(.35, 1, sm(.1, .6, a)) * (1 + .05 * Math.sin((T || 0) * 3 + i)))); const y0 = 1.62 - .8 * (1 - m);
      P.forEach((p, i) => { p.k = (p.k + d * .34) % 1; const on = i / N < a * 1.1 - .06 ? 1 : 0; ac.setMatrixAt(i, M4.compose(O.set(p.x + .12 * Math.sin(p.w + (T || 0)), mix(2.35, y0, p.k), p.z), Q.identity(), S1.setScalar(Math.max(.001, on * Math.sin(p.k * Math.PI))))); }); ac.instanceMatrix.needsUpdate = true;
      D.forEach((p, i) => { p.k = (p.k + d * .30) % 1; const v = dir < 0 ? 1 - p.k : p.k, on = dir ? 1 : i % 9 === 0 ? .8 : 0; ca.setMatrixAt(i, M4.compose(O.set(p.x + .2 * Math.sin(p.w + v * 4), mix(y0 - .1, 3.25, v), p.z), Q.identity(), S1.setScalar(Math.max(.001, on * Math.sin(p.k * Math.PI))))); }); ca.instanceMatrix.needsUpdate = true;
      la.show = a > .3; lc.set(dir > 0 ? 'カルシウムなどが出ていく' : dir < 0 ? 'カルシウムなどがもどる' : 'カルシウムなど');
    };
  }
});

// ③ 青い光で、樹脂の分子が手をつなぐ
figure('fig3d-3', {
  bg: 0xe9eef8, size: 7, fov: 30, hemi: 1.45, sunI: 1.3, cam: { tgt: [0, 1.75, 0], dist: 12.2, th: .30, ph: .14 }, auto: 8,
  steps: [{ b: '①つめる', note: '短い分子が、ばらばらに動いています。だから樹脂はやわらかく、すみまで入ります。白い玉は、かたい粒です。' }, { b: '②光をあてる', note: '青い光があたると、分子が次々に手をつなぎます。長いあみ目になって、動けなくなり、かたくなります。' }, { b: '③厚すぎると', note: '光は、下へ行くほど弱くなります。いちどに厚くつめると、底がやわらかいまま残ってしまいます。' }],
  ctl: [{ id: 'h', label: '1回につめる厚さ', min: 1, max: 5, step: .5, val: 2, fmt: v => v + 'mm' }],
  build(s) {
    const g = s.scene, W = 4.2, D = 1.9, U = .62, tm = phy(0xf3e6c8, .45); add(g, new THREE.BoxGeometry(W + 1.7, .5, D + .2), tm, 0, -.25, -.1); for (const x of [-1, 1]) add(g, new THREE.BoxGeometry(.8, 5 * U + .35, D + .2), tm, x * (W / 2 + .42), 2.5 * U + .16, -.1); add(g, new THREE.BoxGeometry(W + 1.7, 5 * U + .35, .2), mat(0xe9d7ae, { roughness: .7 }), 0, 2.5 * U + .16, -D / 2 - .1);
    const N = 330, st = inst(new THREE.CapsuleGeometry(.036, .26, 4, 8), mat(0xffffff, { roughness: .35 }), N, g), P = Array.from({ length: N }, () => ({ x: (R() - .5) * (W - .2), y: R(), z: (R() - .5) * (D - .25), q: new THREE.Quaternion().setFromEuler(E3.set(R() * 6, R() * 6, R() * 6)), w: R() * 6, n: R(), c: 0 }));
    const F = 46, fl = inst(new THREE.SphereGeometry(.13, 20, 14), phy(0xffffff, .25), F, g), FP = Array.from({ length: F }, () => ({ x: (R() - .5) * (W - .4), y: .05 + R() * .9, z: (R() - .5) * (D - .5), k: .5 + R() * .9 })), LN = 460, lk = new THREE.LineSegments(new THREE.BufferGeometry(), new THREE.LineBasicMaterial({ color: 0x1d5fd0, transparent: true, opacity: .8 })); lk.frustumCulled = false; lk.geometry.setAttribute('position', new THREE.BufferAttribute(new Float32Array(LN * 6), 3)); g.add(lk);
    const gel = add(g, new THREE.BoxGeometry(W, 1, D), new THREE.MeshPhysicalMaterial({ color: 0xfff1cf, transparent: true, opacity: .24, roughness: .2, depthWrite: false }), 0, .5, 0, false); gel.renderOrder = 4;
    const lm = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, side: THREE.DoubleSide, uniforms: { k: { value: 0 }, h: { value: 1 }, y1: { value: 3 } }, vertexShader: 'varying vec3 p;void main(){p=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}', fragmentShader: 'varying vec3 p;uniform float k,h,y1;void main(){float d=max(h-p.y,0.),w=.40+max(y1-p.y,0.)*1.5,a=exp(-d*.95)*smoothstep(min(w,2.1),min(w,2.1)*.55,abs(p.x))*step(p.y,y1);gl_FragColor=vec4(mix(vec3(.16,.42,1.),vec3(.55,.80,1.),a*a),a*k*.34);}' }), bmz = []; for (let i = 0; i < 4; i++) { const o = add(g, new THREE.PlaneGeometry(W, 5).translate(0, 2.5, 0), lm, 0, 0, -.7 + i * .46, false); o.renderOrder = 5; bmz.push(o); }
    const lamp = new THREE.Group(); g.add(lamp); add(lamp, new THREE.CylinderGeometry(.62, .46, .9, 40), phy(0x59646f, .3), 0, .45, 0); const gl = flat(0x5aa2ff); add(lamp, new THREE.CylinderGeometry(.40, .40, .05, 36), gl, 0, -.01, 0); const ar = [-1, 0, 1].map(x => { const a = arrow(0x3a86ff, .05); g.add(a); return [a, x]; });
    const l0 = s.label('青い光', [0, .55, .6], { obj: lamp, dk: true, pri: 3 }), l1 = s.label('かたまった', [-1.1, 0, D / 2], { acc: true, pri: 3 }), l2 = s.label('やわらかいまま', [1.0, 0, D / 2], { pri: 4 }); s.label('歯', [W / 2 + .45, 2.5, .9]);
    let h = 2, L = 0, cu = 0, last = 2; const pp = P.map(() => V(0, 0, 0)); s.onStep = i => { setCtl(s, 'h', [2, 2, 5][i], [2, 2, 5][i] + 'mm'); if (i === 0 || i === 2) { cu = 0; P.forEach(p => p.c = 0); } };
    return (T, dt) => {
      const d = dt || .1, t = T || 0; if (Math.abs(s.v.h - last) > .01) { last = s.v.h; cu = 0; P.forEach(p => p.c = 0); s.st = Math.min(s.st, .2); } h += (s.v.h - h) * (1 - Math.exp(-4 * d)); const H = h * U, on = s.step === 0 ? 0 : s.st > 1.2 ? 1 : 0; L += (on - L) * (1 - Math.exp(-5 * d)); lm.uniforms.k.value = L; lm.uniforms.h.value = H; lm.uniforms.y1.value = lamp.position.y - .02; gel.scale.y = H; gel.position.y = H / 2; lamp.position.y = mix(H + 1.9, H + .75, sm(0, 1, L)) ; gl.color.set(0x9db4cf).lerp(C.set(0x6fb0ff), L);
      ar.forEach(([a, x]) => { a.visible = L > .3; const f = (t * .9 + x * .2) % 1; a.set(V(x * .3, H + .62, .3), V(x * .75, H + .1 - .25 * f, .3)); });
      let hard = 0, soft = 0; P.forEach((p, i) => { const y = .06 + p.y * (H - .12), dep = (H - y) / U, I = Math.exp(-dep * .62), can = I > .19 + p.n * .10; if (on && can) p.c = Math.min(1, p.c + d * (.25 + I * 1.4) * (.5 + p.n)); if (p.y < .3) p.c > .5 ? hard++ : soft++; const j = 1 - p.c * .96, v = pp[i]; v.set(p.x + .11 * j * Math.sin(t * 1.7 + p.w), y + .07 * j * Math.sin(t * 2.1 + p.w * 2), p.z + .09 * j * Math.cos(t * 1.4 + p.w)); Q.setFromAxisAngle(S1.set(.3, .8, .5).normalize(), j * t * .7 + p.w * (j)).multiply(p.q); st.setMatrixAt(i, M4.compose(v, Q, S1.set(1, 1, 1))); st.setColorAt(i, C.set(0xf0a24a).lerp(new THREE.Color(0x2f7be8), p.c)); }); st.instanceMatrix.needsUpdate = true; st.instanceColor.needsUpdate = true;
      FP.forEach((p, i) => fl.setMatrixAt(i, M4.compose(O.set(p.x, .1 + p.y * (H - .2), p.z), Q.identity(), S1.setScalar(p.k)))); fl.instanceMatrix.needsUpdate = true;
      const A = lk.geometry.attributes.position; let n = 0; for (let i = 0; i < N && n < LN; i++) if (P[i].c > .55) for (let j = i + 1; j < N && n < LN; j++) if (P[j].c > .55 && pp[i].distanceToSquared(pp[j]) < .105) { A.setXYZ(n * 2, pp[i].x, pp[i].y, pp[i].z); A.setXYZ(n * 2 + 1, pp[j].x, pp[j].y, pp[j].z); n++; } lk.geometry.setDrawRange(0, n * 2); A.needsUpdate = true;
      l1.show = L > .5 && s.st > 3; l1.at(-1.1, H * .8, D / 2 + .1); const q = soft > hard && on && s.st > 3; l2.show = s.step === 0 || q; l2.at(1.0, s.step === 0 ? H * .55 : .25, D / 2 + .1);
    };
  }
});
