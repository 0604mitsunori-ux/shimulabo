// 免疫：解説の3D図解。1枚目＝樹状細胞の食作用と抗原提示／2枚目＝形の合うB細胞だけがふえて抗体を出す／3枚目＝キラーT細胞。色と形（▲■●）は上のシミュレーターと同じ
import { THREE, figure, mat, add } from '../../assets/three/fig3d.js';
const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), UP = V(0, 1, 0), TAU = Math.PI * 2;
const lerp = (a, b, k) => a + (b - a) * k, clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), sm = (a, b, x) => { x = clamp((x - a) / (b - a)); return x * x * (3 - 2 * x); };
const mkR = seed => () => (seed = (seed * 16807) % 2147483647) / 2147483647;
const _m = new THREE.Matrix4(), _q = new THREE.Quaternion(), _s = V(), _p = V(), qUp = n => new THREE.Quaternion().setFromUnitVectors(UP, n);
// いくつかの形を1つにまとめる（たくさん置いても軽い）
function merge(list) { const P = [], N = []; for (const [g, p = [0, 0, 0], r = [0, 0, 0]] of list) { const q = g.index ? g.toNonIndexed() : g.clone(); q.applyMatrix4(_m.compose(_p.set(...p), _q.setFromEuler(new THREE.Euler(...r)), _s.set(1, 1, 1))); for (const x of q.attributes.position.array) P.push(x); for (const x of q.attributes.normal.array) N.push(x); } const o = new THREE.BufferGeometry(); o.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); o.setAttribute('normal', new THREE.Float32BufferAttribute(N, 3)); return o; }
const inst = (parent, geo, m, n) => { const o = new THREE.InstancedMesh(geo, m, n); o.frustumCulled = false; parent.add(o); o.put = (i, p, q, k = 1) => { _m.compose(p, q, _s.setScalar(Math.max(k, 0.0001))); o.setMatrixAt(i, _m); }; o.done = () => { o.instanceMatrix.needsUpdate = true; }; return o; };
// 抗原の形（▲■●）と、それがはまるくぼみ
const AG = [new THREE.ConeGeometry(0.19, 0.32, 3), new THREE.BoxGeometry(0.25, 0.25, 0.25), new THREE.SphereGeometry(0.16, 14, 10)];
const CUP = [new THREE.CylinderGeometry(0.24, 0.04, 0.28, 3, 1, true), new THREE.CylinderGeometry(0.24, 0.24, 0.24, 4, 1, true, Math.PI / 4), new THREE.SphereGeometry(0.21, 16, 8, 0, TAU, Math.PI / 2, Math.PI / 2)], CUPY = [0.36, 0.36, 0.42];
const REC = CUP.map((g, i) => merge([[g, [0, CUPY[i], 0]], [new THREE.CylinderGeometry(0.05, 0.05, 0.26, 6), [0, 0.1, 0]]]).scale(0.74, 0.74, 0.74));
const AGC = [0xf0962e, 0x3f8fd8, 0x4fb56a];                                                          // ▲オレンジ ■青 ●緑（抗原の色）
// 細胞：外側はすき通り、中に核が見える
function cell(parent, color, r, { nuc = 0.5, op = 0.5, nc } = {}) {
  const g = new THREE.Group(); const geo = new THREE.SphereGeometry(r, 30, 20); g.add(new THREE.Mesh(geo, mat(color, { side: THREE.BackSide, transparent: true, opacity: 0.75, depthWrite: false }))); const f = new THREE.Mesh(geo, mat(color, { transparent: true, opacity: op, depthWrite: false, roughness: 0.3 })); f.renderOrder = 3; g.add(f);
  if (nuc) { const k = new THREE.Color(nc ?? color).multiplyScalar(0.62), n = new THREE.Mesh(new THREE.SphereGeometry(r * nuc, 18, 13), mat(k.getHex(), { roughness: 0.55 })); n.position.set(-r * 0.12, -r * 0.05, -r * 0.05); g.add(n); g.nuc = n; } g.front = f; parent.add(g); return g;
}
const fib = n => Array.from({ length: n }, (_, i) => { const y = 1 - 2 * (i + 0.5) / n, a = i * 2.39996, r = Math.sqrt(1 - y * y); return V(r * Math.cos(a), y, r * Math.sin(a)); });
// 受容体を細胞の表面に植える
function receptors(g, shape, color, r, n = 14) { const D = fib(n), I = inst(g, REC[shape], mat(color, { side: THREE.DoubleSide, roughness: 0.4 }), n); D.forEach((d, i) => I.put(i, d.clone().multiplyScalar(r - 0.03), qUp(d))); I.done(); return I; }
// 細菌：表面に抗原がならぶ
function germ(parent, shape, color = 0xa9506f) { const g = new THREE.Group(); const b = new THREE.Mesh(new THREE.CapsuleGeometry(0.42, 0.7, 10, 24), mat(color, { roughness: 0.45 })); b.rotation.z = Math.PI / 2; g.add(b); const S = []; for (let i = 0; i < 26; i++) { const x = -0.75 + 1.5 * ((i + 0.5) / 26), a = i * 2.39996, c = clamp(x, -0.35, 0.35), dx = x - c, rr = Math.sqrt(Math.max(0, 0.42 * 0.42 - dx * dx)), n = V(dx, rr * Math.cos(a), rr * Math.sin(a)).normalize(); S.push({ p: V(c, 0, 0).addScaledVector(n, 0.42), n }); } const I = inst(g, AG[shape], mat(AGC[shape], { roughness: 0.4 }), S.length); S.forEach((q, i) => I.put(i, q.p.clone().addScaledVector(q.n, 0.1), qUp(q.n), 0.8)); I.done(); g.S = S; g.ag = I; g.body = b; parent.add(g); return g; }

// ---- 1枚目：食作用と抗原提示 ----
figure('fig3d-1', {
  bg: 0xf8ebe4, fov: 30, shadows: false, hemi: 1.7, sunI: 2.3, swing: 0.14, phMin: -0.2,
  cam: { tgt: [0.6, 0, 0], dist: 9.6, th: 0.1, ph: 0.2 }, auto: 7,
  steps: [
    { b: '見つける', note: '体に入ってきた病原体に、樹状細胞が近づきます。', cam: { tgt: [0.7, 0, 0], dist: 10, th: 0.12, ph: 0.22 }, sec: 5 },
    { b: '包みこむ', note: '細胞の一部がうでのようにのび、病原体をすっぽり包んで、中へ取りこみます。これが食作用です。', cam: { tgt: [0.7, 0, 0], dist: 8.6, th: 0.3, ph: 0.22 }, sec: 8 },
    { b: '分解する', note: '取りこんだ病原体を、細胞の中でばらばらに分解します。', cam: { tgt: [0.4, 0, 0], dist: 7.6, th: 0.1, ph: 0.16 }, sec: 6 },
    { b: '知らせる', note: '分解したかけら（抗原 ▲）を表面に出して、T細胞に見せます。これが抗原提示です。▲と形の合うT細胞だけが、はたらき始めます。', cam: { tgt: [1.2, -0.35, 0], dist: 10.9, th: 0.05, ph: 0.16 }, sec: 8 },
  ],
  build(s) {
    const R = mkR(77), NU = 72, NW = 50, geo = new THREE.SphereGeometry(1, NU, NW), pos = geo.attributes.position, n = pos.count, U = [], W = [], AL = [];
    const ARM = [[-1, 0.25, 0.2], [-0.55, 0.85, 0.15], [-0.45, -0.85, 0.3], [0.25, 0.95, -0.35], [0.25, -0.95, -0.2], [-0.35, 0.1, 0.95], [-0.5, -0.25, -0.9], [0.2, 0.35, -0.95]].map(a => V(...a).normalize());
    for (let i = 0; i < n; i++) { const u = V(pos.getX(i), pos.getY(i), pos.getZ(i)); U.push(u); W.push(ARM.map(a => Math.exp(-((u.angleTo(a) / 0.27) ** 2)))); AL.push(Math.acos(clamp(u.x, -1, 1))); }
    const g = new THREE.Group(); s.scene.add(g); g.add(new THREE.Mesh(geo, mat(0x5fb56b, { side: THREE.BackSide, transparent: true, opacity: 0.8, depthWrite: false }))); const fr = new THREE.Mesh(geo, mat(0x6cc47a, { transparent: true, opacity: 0.5, depthWrite: false, roughness: 0.3 })); fr.renderOrder = 3; g.add(fr);
    const nuc = new THREE.Mesh(new THREE.SphereGeometry(0.52, 26, 20), mat(0x2f7a48)); nuc.position.set(-0.45, -0.1, 0); nuc.scale.set(0.85, 1.05, 0.9); g.add(nuc);
    const bac = germ(s.scene, 0), ves = new THREE.Mesh(new THREE.SphereGeometry(0.98, 26, 20), mat(0xffffff, { transparent: true, opacity: 0.32, depthWrite: false })); ves.scale.set(1, 0.72, 0.72); ves.renderOrder = 2; s.scene.add(ves);
    const NB = 34, bit = inst(s.scene, new THREE.IcosahedronGeometry(0.12, 0), mat(0xa9506f, { flatShading: true }), NB), NA = 12, pc = inst(s.scene, AG[0], mat(AGC[0], { roughness: 0.4 }), NA), stalk = inst(s.scene, new THREE.CylinderGeometry(0.05, 0.05, 0.3, 8), mat(0x2f7a48), NA);
    const B0 = Array.from({ length: NB }, () => [V((R() - 0.5) * 1.1, (R() - 0.5) * 0.6, (R() - 0.5) * 0.6), V((R() - 0.4) * 1.5, (R() - 0.5) * 1.6, (R() - 0.3) * 1.3), R() * 6]);
    const D = [[1, 0.12, 0.25], [0.82, 0.55, 0.35], [0.85, -0.45, 0.35], [0.55, 0.05, 0.85], [0.35, 0.62, 0.7], [0.3, -0.6, 0.75], [-0.2, 0.55, 0.85], [-0.2, -0.5, 0.85], [0.7, 0.75, -0.2], [0.72, -0.72, -0.1], [-0.1, 0.05, 1], [0.95, -0.12, -0.35]].map(a => V(...a).normalize());
    const T1 = cell(s.scene, 0x4a90e2, 0.85); receptors(T1, 0, 0x1f5fb0, 0.85, 16); const T2 = cell(s.scene, 0x4a90e2, 0.62); receptors(T2, 1, 0x1f5fb0, 0.62, 14);
    const L0 = s.label('樹状細胞', [-0.7, 1.95, 0], { acc: true }), L1 = s.label('病原体', [0, 0, 0]), L2 = s.label('抗原のかけら', [0, 0, 0]), L3 = s.label('形の合うT細胞', [0, 0, 0]), L4 = s.label('合わないT細胞', [0, 0, 0]);
    const p = V(), q = new THREE.Quaternion(), o = V(); let sh = [0, 0, 0, 0];
    return (t, dt) => {
      const k = s.step, st = s.st; let bx, ring = 0, close = 0, dent = 0, frag = 0, show = 0;
      if (k === 0) { bx = lerp(4.4, 2.75, sm(0, 3.5, st)); ring = 0.12 * sm(2, 3.5, st); } else if (k === 1) { const a = sm(0.2, 1.8, st), b = sm(1.6, 2.7, st), c = sm(2.7, 4.2, st); bx = lerp(lerp(2.75, 2.15, a), 0.62, c); ring = 1.35 * a * (1 - c); dent = 0.35 * a * (1 - c); close = b * (1 - c); } else { bx = 0.62; frag = k === 2 ? sm(0.4, 3.2, st) : 1; show = k === 3 ? sm(0.2, 2.0, st) : 0; }
      const K = Math.min(1, dt * 8); sh = [lerp(sh[0], ring, K), lerp(sh[1], dent, K), lerp(sh[2], close, K), lerp(sh[3], bx, k === 0 && Math.abs(sh[3] - bx) > 1 ? 1 : K)];
      for (let i = 0; i < n; i++) { const u = U[i], a = AL[i]; let r = 1.22 + 0.05 * Math.sin(3 * u.y + t * 1.1) + 0.05 * Math.sin(4 * u.z - t * 0.9 + u.x * 2); const w = W[i]; for (let j = 0; j < 8; j++) r += w[j] * (0.72 + 0.12 * Math.sin(t * 1.2 + j * 1.7)); r += sh[0] * Math.exp(-(((a - 0.47) / 0.17) ** 2)) - sh[1] * Math.exp(-((a / 0.36) ** 2)); let x = u.x * r, y = u.y * r, z = u.z * r; if (sh[2] > 0.01 && x > 1.3) { const c = 1 - sh[2] * 0.93 * sm(1.9, 2.75, x); y *= c; z *= c; if (x > 2.3) x += 0.25 * sh[2]; } pos.setXYZ(i, x, y, z); } pos.needsUpdate = true; geo.computeVertexNormals();
      const inside = k > 1 || (k === 1 && st > 2.7), kb = 1 - sm(0.05, 0.6, frag); bac.visible = kb > 0.02; bac.scale.setScalar(Math.max(0.01, 0.9 * (inside ? lerp(1, 0.86, sm(2.7, 4, k === 1 ? st : 9)) : 1) * kb)); bac.position.set(sh[3], 0.06 * Math.sin(t * 1.5), 0.05); bac.rotation.set(t * 0.4, 0, 0.12 * Math.sin(t)); ves.visible = inside && frag < 0.95; ves.position.copy(bac.position); ves.material.opacity = 0.34 * (1 - frag) * (k === 1 ? sm(2.7, 3.6, st) : 1);
      for (let i = 0; i < NB; i++) { const b = B0[i], z = sm(0.02, 0.35, frag) * (1 - 0.75 * show); p.lerpVectors(b[0], b[1], frag); p.x = lerp(p.x + 0.62, b[1].x * 0.7, frag * 0.6); p.x += 0.05 * Math.sin(t + b[2]); p.y += 0.05 * Math.cos(t * 0.9 + b[2]); q.setFromAxisAngle(UP, b[2] + t * 0.5); bit.put(i, p, q, z * lerp(1, 0.6, frag)); } bit.done();
      for (let i = 0; i < NA; i++) { const d = D[i]; o.copy(d).multiplyScalar(1.24 + 0.3); p.copy(B0[i][1]).multiplyScalar(0.55).lerp(o, show); pc.put(i, p, q.identity().slerp(qUp(d), show), sm(0.1, 0.4, frag) * 0.8); stalk.put(i, o.copy(d).multiplyScalar(1.32), qUp(d), show); } pc.done(); stalk.done();
      const a = k === 3 ? sm(1.2, 3.2, st) : 0, d = V(1, 0.12, 0.25).normalize(); T1.visible = T2.visible = k === 3; p.copy(d).multiplyScalar(1.24 + 0.3 + 0.28 + 0.8); T1.position.set(5.6, 1.6, 0).lerp(p, a); q.setFromUnitVectors(fib(16)[7], d.clone().negate()); T1.quaternion.copy(q); T1.rotation.x += 0.0; const pu = 1 + (a > 0.98 ? 0.03 * Math.sin(t * 6) : 0); T1.scale.setScalar(pu); T2.position.set(1.95 + 0.2 * Math.sin(t * 0.9), -1.85 + 0.12 * Math.sin(t * 1.2), 0.5); T2.rotation.set(t * 0.3, t * 0.4, 0);
      L1.show = k < 2 && (k === 0 || st < 2.8); L1.at(bac.position.x, 0.85, 0); L2.show = k === 3 || (k === 2 && st > 2); if (k === 2) L2.at(0.9, -1.0, 0.6); else L2.at(0.35, 1.35, 0.9); L3.show = k === 3 && st > 1.6; L3.at(T1.position.x + 0.2, T1.position.y + 1.05, 0); L4.show = k === 3; L4.at(T2.position.x - 1.9, T2.position.y - 0.45, 0.5);
    };
  },
});

// ---- 2枚目：B細胞と抗体 ----
const ARM_A = 0.66, ABG = shape => { const L = [[new THREE.CapsuleGeometry(0.06, 0.42, 2, 6), [-0.065, -0.3, 0]], [new THREE.CapsuleGeometry(0.06, 0.42, 2, 6), [0.065, -0.3, 0]]]; for (const e of [-1, 1]) { L.push([new THREE.CapsuleGeometry(0.075, 0.36, 2, 6), [e * 0.2, 0.14, 0], [0, 0, -e * ARM_A]]); L.push([CUP[shape], [e * 0.42, 0.43, 0], [0, 0, -e * ARM_A]]); } return merge(L); };
figure('fig3d-2', {
  bg: 0x12283a, fog: [13, 28], fov: 30, shadows: false, hemi: 1.75, sunI: 2.4, swing: 0.12, phMin: -0.2,
  cam: { tgt: [0, 0.3, 0], dist: 10, th: 0.05, ph: 0.15 }, auto: 7,
  steps: [
    { b: '選ばれる', note: 'B細胞は、1個ずつ受容体の形がちがいます。抗原 ▲ とくっつけるのは、くぼみの形が合う1個だけです。', cam: { tgt: [0, 0.35, 0], dist: 10.4, th: 0.05, ph: 0.15 } },
    { b: 'ふえる', note: '選ばれたB細胞は、同じ抗原を見分けるヘルパーT細胞（青）に活性化されて、分裂してふえます。', cam: { tgt: [-0.45, 0.1, 0], dist: 11.2, th: 0.2, ph: 0.2 } },
    { b: '抗体', note: 'ふえた細胞は形質細胞（オレンジ）になり、Y字の抗体をたくさん放出します。一部は記憶細胞として残ります。', cam: { tgt: [0, 0.1, 0], dist: 11.2, th: -0.05, ph: 0.2 }, sec: 8 },
    { b: 'くっつく', note: '抗体は、▲をもつ病原体にだけくっつきます。形のちがう ■ にはくっつきません。抗体のついた病原体は、マクロファージなどの食作用で取りのぞかれます。', cam: { tgt: [0.2, -0.05, 0], dist: 8.8, th: 0.1, ph: 0.14 }, sec: 9 },
  ],
  build(s) {
    const R = mkR(99), GA = new THREE.Group(), GB = new THREE.Group(); s.scene.add(GA, GB); const YE = 0xf0c53a, F = fib(16);
    const mkB = (sh, r) => { const c = cell(GA, YE, r, { nc: 0xe08a2a }); receptors(c, sh, 0xd7f0ff, r, 16); return c; };
    const bL = mkB(1, 0.8), bR = mkB(2, 0.8), CL = Array.from({ length: 8 }, () => mkB(0, 0.8)), th = cell(GA, 0x4a90e2, 0.8); receptors(th, 0, 0xbfe0ff, 0.8, 14);
    const slots = [[0, 0, 0.3], [-1.75, 0.75, -0.4], [1.75, 0.7, -0.4], [0.1, 1.75, -0.9], [-1.5, -1.05, 0], [1.55, -1.0, 0], [-3.2, -0.3, -1.1], [3.2, -0.25, -1.1]].map(a => V(...a));
    const NG = 9, ag = inst(GA, AG[0], mat(AGC[0], { roughness: 0.4 }), NG), dock = [0, 1, 2, 3, 4].map(i => F[i]), away = Array.from({ length: NG }, (_, i) => V((R() - 0.5) * 7.5, 2.3 + R() * 0.8, (R() - 0.5) * 2));
    const NY = 110, Yg = ABG(0), ab = inst(s.scene, Yg, mat(0x58d3cf, { side: THREE.DoubleSide, roughness: 0.35 }), NY), Y = Array.from({ length: NY }, (_, i) => ({ c: i % 6, d: V(R() - 0.5, R() - 0.5, R() - 0.35).normalize(), u: R(), a: V(R() - 0.5, R() - 0.5, R() - 0.5).normalize(), w: R() * 6 }));
    const g1 = germ(GB, 0), g2 = germ(GB, 1, 0x7f6bb0); g1.scale.setScalar(1.35); g2.scale.setScalar(1.15);
    const L1 = s.label('形の合うB細胞', [0, 0, 0], { acc: true }), L2 = s.label('合わない', [-2.9, -1.5, 0]), L3 = s.label('合わない', [2.9, -1.5, 0]), L4 = s.label('ヘルパーT細胞', [0, 0, 0]), L5 = s.label('形質細胞', [0, 0, 0]), L6 = s.label('抗体', [0, 0, 0], { acc: true }), L7 = s.label('記憶細胞', [0, 0, 0]), L8 = s.label('▲をもつ病原体', [-1.5, -1.5, 0]), L9 = s.label('■をもつ病原体', [2.2, 0.75, 0]);
    const p = V(), q = new THREE.Quaternion(), n = V(), h = V(), cY = new THREE.Color(YE), cO = new THREE.Color(0xf08a2c), cN = new THREE.Color(0xe08a2a); let pz = 0;
    return (t, dt) => {
      const k = s.step, st = s.st; GA.visible = k < 3; GB.visible = k === 3;
      const grow = k === 0 ? 0 : k === 1 ? sm(1.8, 5.2, st) * 3 : 3, num = k === 0 ? 1 : Math.min(8, 2 ** Math.ceil(grow)), pl = k === 2 ? sm(0, 1.4, st) : 0;
      for (const [b, x] of [[bL, -2.9], [bR, 2.9]]) { b.visible = k === 0; b.position.set(x, -0.25 + 0.08 * Math.sin(t + x), 0); b.rotation.y = 0.3 * Math.sin(t * 0.5 + x); }
      CL.forEach((c, i) => { c.visible = i < num; const gen = i === 0 ? 0 : Math.floor(Math.log2(i)) + 1, a = i === 0 ? 1 : sm(gen - 1, gen, grow), par = i === 0 ? 0 : i - 2 ** (gen - 1); p.copy(k === 0 ? V(0, -0.25, 0) : slots[i]); if (i) p.lerpVectors(slots[par], slots[i], a); if (k > 0 && i === 0) p.lerpVectors(V(0, -0.25, 0), slots[0], sm(0, 1, k === 1 ? st : 9)); p.y += 0.06 * Math.sin(t * 1.2 + i); c.position.copy(p); const mem = i > 5, o = mem ? 0 : pl, sc = k === 0 ? 1 : 0.86 * (i ? 0.75 + 0.25 * a : 1); c.scale.set(sc * (1 + 0.3 * o), sc * (1 - 0.06 * o), sc * (1 - 0.06 * o)); c.rotation.set(0, k === 0 ? 0 : 0.2 * Math.sin(t * 0.4 + i), 0.2 * o * Math.sin(i * 2)); c.front.material.color.copy(cY).lerp(cO, o); c.children[0].material.color.copy(c.front.material.color); c.children[3].visible = o < 0.5; });
      for (let i = 0; i < NG; i++) { const on = i < 5, a = on ? sm(0.3 + i * 0.25, 1.9 + i * 0.25, st) : 0; p.copy(away[i]); p.y += 0.2 * Math.sin(t + i); p.x += 0.3 * Math.sin(t * 0.5 + i * 2); q.setFromAxisAngle(UP, t * 0.5 + i); if (on) { n.copy(dock[i]); h.copy(n).multiplyScalar(0.8 + 0.28); h.y += CL[0].position.y; h.x += CL[0].position.x; h.z += CL[0].position.z; p.lerp(h, k === 0 ? a : 1); q.slerp(qUp(n.negate()), k === 0 ? a : 1); } ag.put(i, p, q, k === 0 ? 0.8 : 0); } ag.done();
      th.visible = k === 1; const ta = k === 1 ? sm(0.1, 1.5, st) * (1 - 0.48 * sm(1.9, 3.2, st)) : 0; th.position.set(lerp(-5.6, -1.62, ta), lerp(1.4, 0.45, ta), 0.6); th.rotation.y = t * 0.2;
      // 抗体：形質細胞からわき出る → 病原体の▲にくっつく
      const rate = k === 2 ? sm(1.0, 2.2, st) : 0; pz += ((k === 3 ? 1 : 0) - pz) * Math.min(1, dt * 3);
      ab.visible = k > 1; if (k > 1) { g1.position.set(-1.35, 0.15 + 0.05 * Math.sin(t), 0); g1.rotation.set(0.25 * Math.sin(t * 0.35), 0.1, 0.18); g1.updateMatrixWorld(); g2.position.set(2.3, -0.7 + 0.06 * Math.sin(t * 1.1), -0.3); g2.rotation.set(t * 0.25, 0.3, -0.3);
        for (let i = 0; i < NY; i++) { const y = Y[i]; if (k === 2) { const u = (y.u + t * 0.16) % 1; p.copy(slots[y.c]).addScaledVector(y.d, 0.8 + u * 2.6); p.y += 0.05 * Math.sin(t * 2 + y.w); q.setFromAxisAngle(y.a, y.w + t * 0.8); ab.put(i, p, q, 0.55 * rate * Math.min(1, Math.min(u, 1 - u) * 7)); } else { const b = i < 24, S = g1.S[i % 26]; const f = _p2.set((y.d.x) * 4.2 + 0.4, y.d.y * 3.2, y.d.z * 1.8 + 0.4); f.x += 0.3 * Math.sin(t * 0.7 + y.w); f.y += 0.3 * Math.cos(t * 0.6 + y.w); p.copy(f); q.setFromAxisAngle(y.a, y.w + t * 0.7); let z = i < 60 ? 0.52 : 0; if (!b && p.distanceTo(g2.position) < 1.25) p.sub(g2.position).setLength(1.25).add(g2.position); if (!b && p.distanceTo(g1.position) < 1.6) p.sub(g1.position).setLength(1.6).add(g1.position);
          if (b) { const a = sm(0.4 + (i % 8) * 0.22, 2.0 + (i % 8) * 0.22, st); n.copy(S.n).transformDirection(g1.matrixWorld); h.copy(S.p).applyMatrix4(g1.matrixWorld); const ax = tilt(n, y.w); q.slerp(ax, a); h.addScaledVector(n, 0.2).sub(_o.set(0.42, 0.43, 0).multiplyScalar(0.52).applyQuaternion(ax)); p.lerp(h, a); } ab.put(i, p, q, z); } } ab.done(); }
      L1.show = k === 0; L1.at(0, -1.75, 0); L2.show = L3.show = k === 0; L4.show = k === 1 && st > 0.5; L4.at(th.position.x, th.position.y + 1.15, 0.5); L5.show = k === 2; L5.at(slots[0].x, slots[0].y + 1.0, 0.6); L6.show = (k === 2 && st > 1.6) || k === 3; if (k === 2) L6.at(-2.6, -1.9, 0.6); else L6.at(-1.5, 1.75, 0); L7.show = k === 2; L7.at(slots[7].x - 0.1, slots[7].y - 1.45, -1); L8.show = L9.show = k === 3;
    };
  },
});
// 抗体の片方のうでの先が n の反対（病原体の表面）を向く向き
const _p2 = V(), _o = V(), _t1 = new THREE.Quaternion(); function tilt(n, spin) { const arm = V(Math.sin(ARM_A), Math.cos(ARM_A), 0), q = new THREE.Quaternion().setFromUnitVectors(arm, n.clone().negate()); return q.premultiply(_t1.setFromAxisAngle(n, spin)); }

// ---- 3枚目：キラーT細胞 ----
figure('fig3d-3', {
  bg: 0xefe7f3, fov: 30, shadows: false, hemi: 1.7, sunI: 2.3, swing: 0.12, phMin: -0.2,
  cam: { tgt: [0, 0.1, 0], dist: 10.6, th: 0.1, ph: 0.2 }, auto: 7,
  steps: [
    { b: 'しるし', note: 'ウイルスに感染した細胞は、ウイルスのかけら（抗原 ●）を表面に出しています。健康な細胞には出ていません。', cam: { tgt: [-0.1, 0.25, 0], dist: 10.8, th: 0.1, ph: 0.16 }, sec: 6 },
    { b: '見分ける', note: 'キラーT細胞は、受容体のくぼみと ● の形が合うことで、感染細胞を見分けてくっつきます。', cam: { tgt: [0.1, 0.3, 0], dist: 10, th: -0.05, ph: 0.14 }, sec: 6 },
    { b: 'こわす', note: '感染細胞をこわして、ウイルスがふえる場所をなくします。となりの健康な細胞はこわしません。', cam: { tgt: [-0.1, 0.2, 0], dist: 11, th: 0.1, ph: 0.16 }, sec: 8 },
  ],
  build(s) {
    const R = mkR(55), h1 = cell(s.scene, 0xf0b9a0, 1.35, { nuc: 0.42, nc: 0xd98a78 }), inf = cell(s.scene, 0xe9a58c, 1.35, { nuc: 0.42, nc: 0xc97a6a }), kt = cell(s.scene, 0x9a63d6, 0.95); const F = fib(18), Kr = receptors(kt, 2, 0xe6d3ff, 0.95, 18);
    const D = fib(22), mk = inst(inf, AG[2], mat(AGC[2], { roughness: 0.35 }), 22), stk = inst(inf, new THREE.CylinderGeometry(0.045, 0.045, 0.2, 8), mat(0xb8705c), 22); D.forEach((d, i) => { mk.put(i, d.clone().multiplyScalar(1.35 + 0.22), qUp(d)); stk.put(i, d.clone().multiplyScalar(1.35 + 0.05), qUp(d)); }); mk.done(); stk.done();
    const NV = 16, vi = inst(s.scene, new THREE.IcosahedronGeometry(0.15, 0), mat(0x3a8f5a, { flatShading: true }), NV), vp = Array.from({ length: NV }, () => [V(R() - 0.5, R() - 0.5, R() - 0.5).setLength(0.72 + R() * 0.35), R() * 6]);
    const NP = 26, pc = inst(s.scene, new THREE.SphereGeometry(0.34, 16, 12), mat(0xe9a58c, { transparent: true, opacity: 0.8 }), NP), pd = fib(NP).map(d => [d, 0.6 + R() * 0.8, R() * 6]), NG = 14, gr = inst(s.scene, new THREE.SphereGeometry(0.085, 10, 8), new THREE.MeshBasicMaterial({ color: 0xff5a7a }), NG);
    const LH = s.label('健康な細胞', [-2.8, -2.05, 0]), LI = s.label('感染細胞', [1.7, -2.1, 0]), LK = s.label('キラーT細胞', [0, 0, 0], { acc: true }), LM = s.label('ウイルスのかけら ●', [1.9, 1.85, 0.4]);
    const p = V(), q = new THREE.Quaternion(), IP = V(1.7, -0.35, 0), dir = V(-0.8, 0.6, 0.12).normalize(); let br = 0;
    return (t, dt) => {
      const k = s.step, st = s.st; h1.position.set(-2.8, -0.55 + 0.05 * Math.sin(t), 0); const a = k === 0 ? 0 : k === 1 ? sm(0.2, 2.2, st) : 1, b = k === 2 ? sm(1.3, 2.6, st) : 0, off = k === 2 ? sm(2.8, 5, st) : 0; br = b;
      p.copy(dir).multiplyScalar(1.35 + 0.22 + 0.32 + 0.93).add(IP); kt.position.set(-0.85 + 0.15 * Math.sin(t * 0.6), 1.65 + 0.08 * Math.sin(t), 0.2).lerp(p, a * (1 - off)); q.setFromUnitVectors(F[14], dir.clone().negate()); kt.quaternion.setFromAxisAngle(UP, t * 0.3).slerp(q, a * (1 - off)); kt.scale.setScalar(1 + (a > 0.98 && b < 0.5 ? 0.03 * Math.sin(t * 8) : 0));
      const sh = k === 2 && b < 1 ? 0.03 * Math.sin(t * 40) * sm(0.4, 1.2, st) : 0; inf.position.set(IP.x + sh, IP.y, 0); inf.visible = b < 0.98; inf.scale.setScalar(1 + 0.08 * sm(0.5, 1.3, k === 2 ? st : 0) - 0.5 * b); q.setFromUnitVectors(D[2], dir); inf.quaternion.copy(q);
      for (let i = 0; i < NV; i++) { const v = vp[i]; p.copy(v[0]).multiplyScalar(1 - 0.2 * b); p.x += IP.x + 0.08 * Math.sin(t + v[1]); p.y += IP.y + 0.08 * Math.cos(t * 1.1 + v[1]); vi.put(i, p, q.setFromAxisAngle(UP, t + v[1]), 1 - sm(0.3, 1, b)); } vi.done();
      const late = k === 2 ? sm(3, 6.5, st) : 0; for (let i = 0; i < NP; i++) { const d = pd[i]; p.copy(d[0]).multiplyScalar(0.7 + d[1] * b * 1.1).add(IP); p.y -= b * 0.5 * late; pc.put(i, p, q.identity(), sm(0.05, 0.4, b) * d[1] * (1 - 0.55 * late)); } pc.done();
      const u0 = k === 2 ? st : -1; for (let i = 0; i < NG; i++) { const u = clamp((u0 - 0.15 - (i % 7) * 0.09) / 0.7); p.copy(dir).multiplyScalar(lerp(1.95, 1.0, u)).add(IP); p.x += 0.24 * Math.sin(i * 2.4) * (0.6 + u); p.z += 0.24 * Math.cos(i * 2.4) + 0.3; gr.put(i, p, q.identity(), u > 0 && u < 1 ? 1 : 0); } gr.done();
      LK.at(kt.position.x, kt.position.y + 1.0, 0.3); LM.show = k === 0; LM.at(3.0, 1.35, 0.5); LI.set(b > 0.6 ? 'こわれた感染細胞' : '感染細胞'); LH.show = true;
    };
  },
});
