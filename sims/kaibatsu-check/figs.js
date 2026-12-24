// 海抜：解説の3D図解（①海抜が低い所だけがあぶないわけではない ②海抜ゼロメートル地帯に入った水は、自然には引かない）
import { THREE, figure, add, mat, flow } from '../../assets/three/fig3d.js';
import { arrow } from '../../assets/three/anim3d.js';
import { house, tree, building } from '../../assets/three/kit3d.js';
const cl = x => Math.max(0, Math.min(1, x)), mix = (a, b, k) => a + (b - a) * k, sm = x => { x = cl(x); return x * x * (3 - 2 * x); }, DS = { side: THREE.DoubleSide };
const water = (o, c = 0x2f8fc8) => mat(c, { transparent: true, opacity: o, roughness: 0.15, depthWrite: false, ...DS });

// ① 立体の町：海・低い土地・川・高台の斜面
const X = 5.2, Z = 2.7, rz = x => 0.75 + 0.5 * Math.sin(x * 0.75 + 0.4), ry = x => mix(-0.02, 1.0, sm((x + 1.6) / 6.2));        // 川の通り道と水面の高さ
const base = (x, z) => mix(-0.95, 0.3, sm((x + 3.7) / 1.5)) + 0.75 * sm((x + 0.1) / 2.6) + 1.95 * sm((x - 2.0 + 0.45 * Math.cos(z * 0.9) + (z > 0 ? z * 0.35 : 0)) / 2.0);
const ter = (x, z) => { const d = Math.abs(z - rz(x)), y = base(x, z), k = sm((x + 3.2) / 0.8); return mix(y, Math.min(y, ry(x) - 0.28), k * (1 - sm((d - 0.28) / 0.24))) + 0.14 * k * Math.exp(-(((d - 0.66) / 0.15) ** 2)) * (1 - sm((x - 2.2) / 0.8)); };   // 川ぞいに低い堤防
function field(s, nx, nz, x0, x1, z0, z1, top, m) { const g = new THREE.PlaneGeometry(1, 1, nx, nz), p = g.attributes.position, o = new THREE.Mesh(g, m); o.frustumCulled = false; s.scene.add(o); o.userData.set = f => { for (let i = 0; i < p.count; i++) { const x = mix(x0, x1, (i % (nx + 1)) / nx), z = mix(z0, z1, Math.floor(i / (nx + 1)) / nz); p.setXYZ(i, x, f(x, z), z); } p.needsUpdate = true; g.computeVertexNormals(); }; o.userData.set(top); return o; }
function skirt(s, pts, y0, m) { const P = [], I = []; pts.forEach(([x, y, z], i) => { P.push(x, y, z, x, y0, z); if (i) { const a = i * 2; I.push(a - 2, a - 1, a, a - 1, a + 1, a); } }); const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(P), 3)); g.setIndex(I); g.computeVertexNormals(); const o = new THREE.Mesh(g, m); o.receiveShadow = true; s.scene.add(o); return o; }
figure('fig3d-1', {
  bg: 0xdceaf1, size: 7, fov: 30, swing: 0.08, phMin: 0.1, cam: { tgt: [0, 0.3, 0], dist: 13, th: 0.16, ph: 0.6 }, auto: 6,
  steps: [
    { b: 'ふだん', note: '海に近い低い土地、川のそば、斜面の下。3つの家は、海抜も場所もちがいます。', cam: { tgt: [0, 0.3, 0], dist: 13, th: 0.16, ph: 0.6 } },
    { b: '津波', note: '津波や高潮では、海の水がおしよせます。海抜が低い場所ほど、影響を受けやすくなります。', cam: { tgt: [0, 0.3, 0], dist: 13, th: 0.16, ph: 0.6 } },
    { b: '洪水', note: '川の水があふれます。海抜がもう少し高くても、川のそばなら水が来ます。', cam: { tgt: [0, 0.3, 0], dist: 13, th: 0.16, ph: 0.6 } },
    { b: '土砂災害', note: '大雨で斜面がくずれます。海抜が高い場所でも、斜面の近くは安全とは言えません。', cam: { tgt: [0.6, 0.65, 0], dist: 13.8, th: -0.46, ph: 0.55 } },
  ],
  build(s) {
    const gm = mat(0xffffff, { vertexColors: true, roughness: 0.95, ...DS }), T = field(s, 132, 84, -X, X, -Z, Z, ter, gm); T.receiveShadow = true; const col = new Float32Array(T.geometry.attributes.position.count * 3), c = new THREE.Color(), pp = T.geometry.attributes.position; for (let i = 0; i < pp.count; i++) { const x = pp.getX(i), y = pp.getY(i), z = pp.getZ(i), d = Math.abs(z - rz(x)); c.set(y < 0.08 ? 0xd9c594 : y < 1.35 ? 0x9cc07a : 0x6f9a5e); if (d < 0.44 && x > -2.6) c.set(0xb7a479); c.offsetHSL(0, 0, 0.02 * Math.sin(x * 9 + z * 7)); col.set([c.r, c.g, c.b], i * 3); } T.geometry.setAttribute('color', new THREE.BufferAttribute(col, 3));
    const so = mat(0xa98256, { roughness: 1, ...DS }), E = (f, n = 80) => Array.from({ length: n + 1 }, (_, i) => f(i / n)); skirt(s, E(u => [mix(-X, X, u), ter(mix(-X, X, u), Z), Z]), -1.15, so); skirt(s, E(u => [X, ter(X, mix(Z, -Z, u)), mix(Z, -Z, u)]), -1.15, so); skirt(s, E(u => [-X, ter(-X, mix(-Z, Z, u)), mix(-Z, Z, u)]), -1.15, so); skirt(s, E(u => [mix(X, -X, u), ter(mix(X, -X, u), -Z), -Z]), -1.15, so);
    const at = (o, x, z, r = 0) => { o.position.set(x, ter(x, z) - 0.02, z); o.rotation.y = r; s.scene.add(o); return o; }; const HS = [[-1.75, -0.9, 0.3], [0.95, 2.22, -0.2], [2.05, -1.25, -0.4]]; HS.forEach(([x, z, r], i) => at(house({ s: 0.4, roof: [0x3f7fb5, 0xc9862e, 0xb84a3a][i] }), x, z, r)); for (const [x, z, k] of [[-1.55, -1.95, 0.25], [-0.7, -1.45, 0.25], [-1.5, -0.05, 0.24], [0.2, -1.9, 0.26], [1.0, -0.65, 0.25], [-0.4, -0.6, 0.24]]) at(house({ s: k, wall: 0xece7dc, roof: 0x9a8f86 }), x, z, x); const bl = at(building({ floors: 4, w: 0.45, d: 0.42, fh: 0.17 }), -0.15, 2.2); for (const [x, z] of [[4.3, -1.6], [4.6, -0.6], [3.9, -2.2], [4.5, 1.6], [3.6, 2.3], [4.8, 0.7], [4.2, 0.3], [4.7, 2.3], [3.4, -0.2]]) at(tree({ h: 0.62 }), x, z);
    // 海（左の面と手前の面つき）。lv＝海面の高さ、run＝おしよせた所
    const SX = 60, sTop = x => 0, sea = field(s, SX, 1, -X, 2.4, -Z + 0.01, Z + 0.005, sTop, water(0.72)), front = field(s, SX, 1, -X, 2.4, 0, 1, () => 0, water(0.5)); front.userData.f = f => { const p = front.geometry.attributes.position; for (let i = 0; i <= SX; i++) { const x = mix(-X, 2.4, i / SX), t = Math.max(f(x), ter(x, Z) - 0.03), b = Math.min(t, ter(x, Z)); p.setXYZ(i, x, t, Z + 0.006); p.setXYZ(i + SX + 1, x, b, Z + 0.006); } p.needsUpdate = true; };
    const rv = field(s, 70, 14, -2.9, X, -1, 1, () => 0, water(0.8, 0x3b9fd6)); rv.userData.f = (up, w) => { const p = rv.geometry.attributes.position; for (let i = 0; i < p.count; i++) { const x = mix(-2.9, X, (i % 71) / 70), k = Math.floor(i / 71) / 14 * 2 - 1, W = 0.42 + w * sm((x + 2.4) / 1.6) * (1 - sm((x - 1.9) / 1.0)), z = rz(x) + k * W; p.setXYZ(i, x, Math.max(ry(x) - 0.1 + up * (1 - sm((x - 2.0) / 1.2)), -0.02), Math.min(Z, z)); } p.needsUpdate = true; rv.geometry.computeVertexNormals(); };
    // くずれる土砂
    const NR = 130, rk = new THREE.InstancedMesh(new THREE.DodecahedronGeometry(0.115), mat(0x8d5f3a, { roughness: 1 }), NR), M = new THREE.Matrix4(), Q = new THREE.Quaternion(), EU = new THREE.Euler(), RK = Array.from({ length: NR }, () => ({ z: -1.3 + (Math.random() - 0.5) * 1.0, d: Math.random() * 1.15, k: 0.6 + Math.random() * 0.9, e: Math.random() * 0.55, f: Math.random() * 6 })); rk.castShadow = true; const scar = field(s, 30, 16, 2.5, 4.15, -1.95, -0.7, (x, z) => ter(x, z) + 0.03 - 0.12 * Math.max(0, Math.abs((z + 1.32) / 0.62) + 0.12 * Math.sin(x * 9) - 0.75), mat(0x9a6a42, { roughness: 1, ...DS })); scar.receiveShadow = true; rk.frustumCulled = false; s.scene.add(rk);
    const LB = [['低い土地', [-1.75, 1.0, -0.9]], ['川のそば', [1.15, -0.25, 2.72]], ['斜面の下', [2.05, 1.9, -1.25]]].map(([t, p]) => s.label(t, p)), LA = [['海の水が来る', [-1.75, 1.0, -0.9]], ['川の水が来る', [1.15, -0.25, 2.72]], ['土砂が来る', [1.5, 2.15, -1.25]]].map(([t, p]) => s.label(t, p, { acc: true })); s.label('海', [-4.4, 0.1, 0.4], { dk: true }); const lr = s.label('川', [-0.75, 0.15, rz(-0.75) + 0.1], { dk: true });
    let lv = 0, up = 0, q = -1; return (t, dt) => {
      const i = s.step, e = Math.min(1, dt * 1.3 + (dt ? 0 : 1)); lv += ((i === 1 ? 1 : 0) - lv) * e; up += ((i === 2 ? 1 : 0) - up) * e; const f = x => (x < mix(-2.6, 0.35, lv) ? 1 : 0) * (0.72 * lv + 0.02 * Math.sin(x * 4 - t * 2)) - (x < mix(-2.6, 0.35, lv) ? 0 : 1) * 0.4; const F = (x, z) => { const y = f(x) + 0.012 * Math.sin(z * 3 + t * 1.6), g = ter(x, z); return y > -0.3 ? y : Math.min(y, g - 0.05); };
      sea.userData.set(F); front.userData.f(f); rv.userData.f(0.5 * up, 1.15 * up); const run = i === 3 ? s.st - 0.4 : -1; rk.visible = scar.visible = run > 0; if (run > 0) { RK.forEach((r, j) => { const k = sm((run - r.d * 0.5) / 1.5), x = mix(3.85 + r.d * 0.35, 2.0 + r.e + 0.25 * r.d, k), z = r.z * (1 + 0.12 * k); Q.setFromEuler(EU.set(k * 7 + r.f, r.f, k * 5)); M.compose(new THREE.Vector3(x, ter(x, z) + 0.05 + 0.1 * r.k * (1 - Math.abs(2 * k - 1)), z), Q, new THREE.Vector3(r.k, r.k, r.k)); rk.setMatrixAt(j, M); }); rk.instanceMatrix.needsUpdate = true; }
      lr.show = i !== 1; LB.forEach((l, j) => { l.show = i !== j + 1; }); LA.forEach((l, j) => { l.show = i === j + 1; });
    };
  },
});

// ② 海抜ゼロメートル地帯（断面）
function slab(s, { x0, x1, d, n = 60, top, bot, mats }) {
  const g = new THREE.BufferGeometry(), w = d / 2, N = n + 1, F = [['t', w], ['b', w], ['t', -w], ['t', w], ['b', -w], ['t', -w]], I = [[], []], P = new Float32Array((F.length * N + 8) * 3), q = (a, b, c, e, m) => I[m].push(a, b, c, a, c, e), e0 = F.length * N;
  for (let i = 0; i < n; i++) { const a = f => f * N + i, b = f => f * N + i + 1; q(a(1), b(1), b(0), a(0), 1); q(a(3), b(3), b(2), a(2), 0); q(a(5), b(5), b(4), a(4), 1); } q(e0 + 1, e0, e0 + 2, e0 + 3, 1); q(e0 + 4, e0 + 5, e0 + 7, e0 + 6, 1);
  g.setAttribute('position', new THREE.BufferAttribute(P, 3)); g.setIndex(I.flat()); g.addGroup(0, I[0].length, 0); g.addGroup(I[0].length, I[1].length, 1); const m = new THREE.Mesh(g, mats); m.receiveShadow = true; m.frustumCulled = false; s.scene.add(m);
  m.userData.update = () => { const p = g.attributes.position; F.forEach(([k, z], f) => { for (let i = 0; i < N; i++) { const x = mix(x0, x1, i / n); p.setXYZ(f * N + i, x, k === 't' ? top(x) : bot(x), z); } }); let i = e0; for (const x of [x0, x1]) for (const z of [w, -w]) for (const k of ['t', 'b']) p.setXYZ(i++, x, k === 't' ? top(x) : bot(x), z); p.needsUpdate = true; g.computeVertexNormals(); }; m.userData.update(); return m;
}
figure('fig3d-2', {
  bg: 0xe8eef0, size: 7, fov: 30, swing: 0.08, phMin: 0, cam: { tgt: [0, 0, 0], dist: 12.2, th: 0.25, ph: 0.26 }, auto: 7,
  steps: [
    { b: 'ふだん', note: '地面が満潮の海面より低い土地です。堤防が海の水を止めています。' },
    { b: '水が入る', note: '高潮などで水が堤防をこえると、低い土地に水がたまっていきます。' },
    { b: '海が引く', note: '海面が下がっても、低い土地は堤防にかこまれているので、たまった水は自然には出ていけません。' },
  ],
  build(s) {
    const D = 3.4, W = 5.3, LAND = -0.75, G = x => { const lev = LAND + (0.95 - LAND) * Math.exp(-(((x + 1.9) / 0.5) ** 4)); return x < -1.9 ? Math.max(mix(-2.1, -1.0, sm((x + 4.4) / 2.2)), mix(-1.2, lev + 0.0, sm((x + 2.7) / 0.5))) : lev + 2.3 * sm((x - 3.5) / 1.4); };
    slab(s, { x0: -W, x1: W, d: D, n: 150, top: G, bot: () => -2.6, mats: [mat(0x9cba7c, DS), mat(0xb08a5e, DS)] });
    const cap = add(s, new THREE.BoxGeometry(0.5, 0.1, D + 0.02), 0xc4c9cc, [-1.9, 0.97, 0]); let sl = 0.25, il = LAND - 0.2, T = 0; const wb = (x0, x1, lv) => slab(s, { x0, x1, d: D - 0.02, n: 70, top: x => Math.max(lv(x), G(x) - 0.06), bot: x => lv(x) > G(x) ? G(x) : G(x) - 0.06, mats: [water(0.75), water(0.5)] }), sea = wb(-W, -1.75, x => sl + 0.025 * Math.sin(x * 3.5 - T * 2)), inn = wb(-1.9, 4.6, x => il + 0.012 * Math.sin(x * 4 + T * 1.6));
    for (const [x, z, r] of [[-0.35, 0.7, 0.1], [0.75, -0.55, 0], [1.75, 0.75, -0.1], [2.85, -0.4, 0.2]]) { const h = house({ s: 0.55, roof: [0xb65b45, 0x3f7fb5][Math.round(x) & 1] }); h.position.set(x, LAND, z); h.rotation.y = r; s.scene.add(h); } const h2 = house({ s: 0.5 }); h2.position.set(4.85, G(4.85) - 0.02, 0.3); s.scene.add(h2); const tr = tree({ h: 0.9 }); tr.position.set(5.0, G(5.0) - 0.03, -0.9); s.scene.add(tr);
    // 満潮の海面の線
    const hi = new THREE.Mesh(new THREE.BoxGeometry(W + 3.6, 0.035, 0.035), new THREE.MeshBasicMaterial({ color: 0xd6352b, toneMapped: false })); hi.position.set(-0.9, 0.25, D / 2 + 0.05); s.scene.add(hi);
    const over = [-1, -0.2, 0.6, 1.3].map(z => flow(s, [[-2.7, 1.2, z], [-1.9, 1.22, z], [-1.35, 0.7, z], [-1.05, -0.4, z]], { n: 14, color: 0x5bb9ee, size: 0.1, speed: 0.55, spread: 0.12 })), no = arrow(0xd6352b, 0.08); s.scene.add(no);
    s.label('堤防', [-1.9, 1.35, 0]); s.label('満潮の海面', [2.6, 0.3, D / 2 + 0.05]); s.label('海', [-4.3, -0.55, D / 2], { dk: true }); const la = s.label('海面より低い土地', [1.0, -1.5, D / 2], { acc: true }), lb = s.label('水がこえる', [-0.8, 1.85, 0], { acc: true }), lc = s.label('水が出ていけない', [0.7, 1.35, 0], { acc: true });
    s.onStep = i => { if (!i) il = LAND - 0.2; if (i === 2) il = 0.12; };
    return (t, dt) => {
      const i = s.step, u = s.st; T = t; sl += ([0.25, 1.12, -0.95][i] - sl) * Math.min(1, dt * (i === 2 ? 1.1 : 1.8) + (dt ? 0 : 1)); if (i === 1 && sl > 0.95) il += (0.12 - il) * Math.min(1, dt * 0.75 + (dt ? 0 : 1)); if (i === 0) il = LAND - 0.2; inn.visible = il > LAND - 0.1; sea.userData.update(); if (inn.visible) inn.userData.update(); over.forEach(o => { o.on = i === 1 && sl > 0.9; o.mesh.visible = o.on; });
      no.visible = i === 2; if (i === 2) { const k = 0.5 + 0.5 * Math.sin(t * 3); no.set([0.2 - 0.15 * k, 0.45, D / 2], [-1.15 - 0.15 * k, 0.45, D / 2]); } la.show = i === 0; lb.show = i === 1; lc.show = i === 2;
    };
  },
});
