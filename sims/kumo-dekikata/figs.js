// 雲のでき方：解説の3D図解。1枚目＝空気がふくらむと、中の粒がおそくなって温度が下がる／2枚目＝上がった空気がふくらみ、冷えて、露点で水のつぶ（雲）になる
// 2枚目の数字は本文と同じ：気温25℃・湿度60%・露点16.3℃ → 雲底 125×(25−16.3)≒約1,100m、雲の前は100mで1℃、雲の中は100mで0.5℃
import { THREE, figure, mat, add } from '../../assets/three/fig3d.js';
import { rbox, house, tree } from '../../assets/three/kit3d.js';
const PI = Math.PI, clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), lerp = (a, b, k) => a + (b - a) * k, sm = (a, b, x) => { x = clamp((x - a) / (b - a)); return x * x * (3 - 2 * x); };
const rnd = (seed => () => (seed = (seed * 16807) % 2147483647) / 2147483647)(2525);
const HOT = new THREE.Color(0xe8542f), MID = new THREE.Color(0xf0b43c), COLD = new THREE.Color(0x2f7fe0), heat = (k, c) => k > 0.5 ? c.copy(MID).lerp(HOT, (k - 0.5) * 2) : c.copy(COLD).lerp(MID, k * 2);

// ---- 1枚目：ピストンの中の空気の粒 ----
figure('fig3d-1', {
  bg: 0xe9edf0, size: 5, fov: 30, hemi: 1.7, sunI: 2.0, swing: 0.1, phMin: 0,
  cam: { tgt: [-0.12, 0.25, 0], dist: 9.5, th: -0.18, ph: 0.24 }, auto: 7,
  steps: [
    { b: 'はじめ', note: '空気を、注射器のような入れ物にとじこめました。空気の粒は、いつも飛び回っています。速いほど、温度が高いということです。' },
    { b: 'ふくらむ', note: '粒がかべを押して、空気がふくらみます。押すのにエネルギーを使うので、粒はおそくなり、温度が下がります。' },
    { b: 'おしちぢめる', note: '反対に、外からおしちぢめると、粒は速くなって温度が上がります。下りてくる空気があたたまるのも、同じしくみです。' },
  ],
  build(s) {
    const X0 = -2.75, R = 1.02, XA = -0.45, XB = 1.35, XC = -1.25, Y = 0.55; const tb = add(s, rbox(7.9, 0.16, 2.6, 0.06), 0xc9d3d8, [-0.1, -0.95, 0]); tb.castShadow = false;
    const gl = new THREE.CylinderGeometry(R + 0.06, R + 0.06, 4.7, 60, 1, true); gl.rotateZ(PI / 2); const tubeM = new THREE.Mesh(gl, mat(0xcfe6f0, { transparent: true, opacity: 0.2, roughness: 0.05, side: THREE.DoubleSide, depthWrite: false })); tubeM.position.set(X0 + 2.35, Y, 0); tubeM.renderOrder = 6; s.scene.add(tubeM); const em = mat(0x8fa6b2, { roughness: 0.3 }); for (const x of [X0, X0 + 4.7]) { const o = add(s, new THREE.TorusGeometry(R + 0.06, 0.05, 12, 70), em, [x, Y, 0]); o.rotation.y = PI / 2; } const cap = add(s, new THREE.CylinderGeometry(R + 0.06, R + 0.06, 0.12, 60), 0x8fa6b2, [X0 - 0.06, Y, 0]); cap.rotation.z = PI / 2; for (const x of [-2.1, 1.4]) add(s, new THREE.BoxGeometry(0.3, 0.42, 1.5), 0x8fa6b2, [x, -0.7, 0]);
    const ps = new THREE.Group(); s.scene.add(ps); const pd = add(s, new THREE.CylinderGeometry(R, R, 0.26, 60), 0x3d6f86, [0.13, 0, 0], ps); pd.rotation.z = PI / 2; const rod = add(s, new THREE.CylinderGeometry(0.13, 0.13, 1.8, 24), 0x9db2bd, [1.1, 0, 0], ps); rod.rotation.z = PI / 2; const hd = add(s, new THREE.CylinderGeometry(0.62, 0.62, 0.16, 44), 0x3d6f86, [2.0, 0, 0], ps); hd.rotation.z = PI / 2; const fill = new THREE.Mesh(new THREE.CylinderGeometry(R - 0.01, R - 0.01, 1, 50).rotateZ(PI / 2), mat(0xffffff, { transparent: true, opacity: 0.2, depthWrite: false })); fill.renderOrder = 5; s.scene.add(fill);
    const N = 54, pm = new THREE.InstancedMesh(new THREE.SphereGeometry(0.085, 18, 14), mat(0xffffff, { roughness: 0.35 }), N), P = Array.from({ length: N }, () => { const a = rnd() * 6.28, r = Math.sqrt(rnd()) * 0.8, u = rnd() * 2 - 1, f = rnd() * 6.28, w = Math.sqrt(1 - u * u); return { p: [X0 + 0.2 + rnd() * (XA - X0 - 0.4), r * Math.cos(a), r * Math.sin(a)], v: [u, w * Math.cos(f), w * Math.sin(f)], q: 0.8 + rnd() * 0.45 }; }), M4 = new THREE.Matrix4(), c = new THREE.Color(); pm.frustumCulled = false; pm.castShadow = true; s.scene.add(pm);
    const am = mat(0xe07a1f), ar = new THREE.Group(), a1 = add(s, new THREE.CylinderGeometry(0.075, 0.075, 0.7, 16), am, [0, 0, 0], ar), a2 = add(s, new THREE.ConeGeometry(0.21, 0.42, 24), am, [0.52, 0, 0], ar); a1.rotation.z = PI / 2; a2.rotation.z = -PI / 2; s.scene.add(ar);
    // 温度計
    const th = new THREE.Group(); th.position.set(-3.5, -0.86, 0.35); s.scene.add(th); add(s, new THREE.CapsuleGeometry(0.16, 2.2, 8, 20), mat(0xffffff, { transparent: true, opacity: 0.55, depthWrite: false }), [0, 1.4, 0], th).castShadow = false; const lm = mat(0xe8542f), lq = add(s, new THREE.CylinderGeometry(0.085, 0.085, 1, 18), lm, [0, 1, 0], th); add(s, new THREE.SphereGeometry(0.25, 26, 18), lm, [0, 0.2, 0], th); for (let i = 0; i < 7; i++) add(s, new THREE.BoxGeometry(0.14, 0.02, 0.02), 0x55636c, [0.2, 0.75 + i * 0.27, 0.1], th).castShadow = false;
    const L0 = s.label('温度', [-3.5, 1.95, 0.35]), L1 = s.label('', [-1.6, 1.85, 0], { acc: true }), L2 = s.label('', [0, 0, 0]); let x = XA, prev = XA;
    return (t, dt) => {
      const k = s.step, go = k === 1 ? XB : k === 2 ? XC : XA; if (s.st > 0.6) { const d = go - x; x += Math.sign(d) * Math.min(Math.abs(d), dt * 1.15 * clamp(Math.abs(d) * 2 + 0.12)); } const f = Math.cbrt((XA - X0) / (x - X0)), T = f * f, h = clamp((T - 0.56) / (1.4 - 0.56));   // 断熱変化の式（単原子の気体）で粒の速さと温度を決める
      for (const o of P) { const sp = 2.5 * f * o.q * dt; for (let a = 0; a < 3; a++) o.p[a] += o.v[a] * sp; if (o.p[0] < X0 + 0.09) { o.p[0] = X0 + 0.09; o.v[0] = Math.abs(o.v[0]); } if (o.p[0] > x - 0.09) { o.p[0] = x - 0.09; o.v[0] = -Math.abs(o.v[0]); } const r = Math.hypot(o.p[1], o.p[2]), rm = R - 0.1; if (r > rm) { const ny = o.p[1] / r, nz = o.p[2] / r, d = o.v[1] * ny + o.v[2] * nz; if (d > 0) { o.v[1] -= 2 * d * ny; o.v[2] -= 2 * d * nz; } o.p[1] = ny * rm; o.p[2] = nz * rm; } }
      heat(h, c); P.forEach((o, i) => { M4.makeTranslation(o.p[0], Y + o.p[1], o.p[2]); pm.setMatrixAt(i, M4); pm.setColorAt(i, c); }); pm.instanceMatrix.needsUpdate = pm.instanceColor.needsUpdate = true; lm.color.copy(c); fill.material.color.copy(c); fill.scale.x = x - X0; fill.position.set((x + X0) / 2, Y, 0); ps.position.set(x, Y, 0); const ly = lerp(0.35, 2.05, h); lq.scale.y = ly; lq.position.y = 0.4 + ly / 2;
      const mv = Math.abs(go - x) > 0.05 && s.st > 0.4 && k > 0; ar.visible = mv || (k > 0); ar.rotation.y = k === 2 ? PI : 0; ar.position.set(k === 2 ? Math.min(x + 1.9, 2.0) : x + 1.0, Y + 1.35, 0); ar.scale.setScalar(mv ? 1 + 0.08 * Math.sin(t * 8) : 0.9); L1.set(k === 1 ? '粒がおそくなる' : k === 2 ? '粒が速くなる' : '空気の粒'); L2.show = k > 0; L2.set(k === 1 ? 'まわりの空気を押す' : '外から押される'); L2.at(ar.position.x + (k === 1 ? 0.25 : -0.1), Y + 1.62, 0); L0.set(k === 1 ? '温度が下がる' : k === 2 ? '温度が上がる' : '温度');
    };
  },
});

// ---- 2枚目：空気のかたまりが上がって雲になる ----
const Tmp = z => z < 1087.5 ? 25 - z / 100 : 25 - 10.875 - (z - 1087.5) / 200;
figure('fig3d-2', {
  bg: 0xbfe0f2, size: 7, fov: 30, hemi: 1.8, sunI: 2.2, swing: 0.1, phMin: -0.05,
  cam: { tgt: [0.1, 2.35, 0], dist: 11.2, th: 0.18, ph: 0.09 }, auto: 7,
  steps: [
    { b: '地上', note: '地面の近くは、上に空気がたくさんのっているので気圧が高く、まわりの空気の粒がぎっしりです。' },
    { b: '上がる', note: '上へ行くほど気圧が低く、まわりから押す力が弱いので、空気のかたまりはふくらみます。ふくらむと温度が下がります。' },
    { b: '雲になる', note: '約1,100mで露点に。ふくみきれなくなった水蒸気が、空気中のちりのまわりで水のつぶになり、白く見えます。これが雲です。' },
    { b: 'もっと上', note: '雲の中でも、上がるほど冷えて水のつぶがふえます。水になるときに熱を出すので、温度の下がり方は半分くらいになります。' },
  ],
  build(s) {
    const YZ = z => 0.72 + z / 2000 * 3.55, ZT = [0, 700, 1130, 1750]; const gd = add(s, new THREE.CylinderGeometry(4.3, 4.0, 0.5, 90), [0x8a6b4d, 0x93bd74, 0x7b5d42].map(c => mat(c)), [0, -0.27, 0]); gd.castShadow = false; for (const [x, z, h] of [[-3.1, -0.5, 0.95], [-2.55, 0.4, 0.7], [3.1, -0.7, 0.9], [2.6, 0.6, 0.7]]) { const q = tree({ h }); q.position.set(x, -0.02, z); s.scene.add(q); } const ho = house({ s: 1 }); ho.scale.setScalar(0.36); ho.position.set(-2.0, -0.02, -0.7); ho.rotation.y = 0.5; s.scene.add(ho);
    // まわりの空気の粒：上ほど少ない（気圧が低い）
    const AN = 460, am = new THREE.InstancedMesh(new THREE.SphereGeometry(0.042, 8, 6), mat(0x5b8fb0, { roughness: 0.5 }), AN), A = []; while (A.length < AN) { const u = rnd(), y = 0.1 + 4.9 * u, x = (rnd() - 0.5) * 7.4, z = (rnd() - 0.5) * 2.6; if (rnd() < Math.exp(-u * 2.3)) A.push([x, y, z, rnd() * 6.28]); } am.frustumCulled = false; s.scene.add(am); const M4 = new THREE.Matrix4();
    // 高さのものさし
    const pole = new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 0.8 }), PX = s.mobile ? 2.75 : 3.3; add(s, new THREE.CylinderGeometry(0.035, 0.035, 4.3, 12), pole, [PX, 2.15, 0.3]).castShadow = false; for (const z of [0, 1000, 2000]) add(s, new THREE.BoxGeometry(0.34, 0.045, 0.06), 0xffffff, [PX, YZ(z), 0.3]).castShadow = false; s.label('2,000m', [PX, YZ(2000) - 0.02, 0.3]); s.label('1,000m', [PX, YZ(1000) - 0.02, 0.3]); s.label('0m', [PX, YZ(0) - 0.02, 0.3]);
    // 露点の高さ（雲底）の面
    const bs = new THREE.Mesh(new THREE.RingGeometry(1.25, 2.05, 70).rotateX(-PI / 2), new THREE.MeshBasicMaterial({ color: 0xffffff, transparent: true, opacity: 0, side: THREE.DoubleSide, depthWrite: false })); bs.position.y = YZ(1087); s.scene.add(bs);
    // 空気のかたまり
    const pc = new THREE.Group(); s.scene.add(pc); const sm_ = mat(0xffffff, { transparent: true, opacity: 0.3, roughness: 0.08, depthWrite: false }), sh = new THREE.Mesh(new THREE.SphereGeometry(1, 50, 36), sm_); sh.renderOrder = 6; pc.add(sh); const IN = 46, im = new THREE.InstancedMesh(new THREE.SphereGeometry(0.05, 12, 9), mat(0xffffff, { roughness: 0.4 }), IN), I = Array.from({ length: IN }, () => { const u = rnd() * 2 - 1, a = rnd() * 6.28, r = Math.cbrt(rnd()) * 0.88, w = Math.sqrt(1 - u * u); return [r * w * Math.cos(a), r * u, r * w * Math.sin(a), rnd() * 6.28]; }); im.frustumCulled = false; pc.add(im);
    // 水のつぶ（雲）：下がそろった、もこもこの形
    const CN = 520, cm = mat(0xffffff, { roughness: 0.9, emissive: 0xffffff, emissiveIntensity: 0.22 }), cl = new THREE.InstancedMesh(new THREE.SphereGeometry(0.1, 10, 8), cm, CN), LP = [[0, 1.3, 0, 0.62], [-0.55, 0.85, 0.1, 0.6], [0.58, 0.9, 0, 0.58], [-1.05, 0.4, 0, 0.52], [1.08, 0.38, 0.1, 0.5], [0, 0.6, 0.3, 0.72], [-0.35, 1.05, -0.2, 0.55], [0.3, 0.35, 0.35, 0.62]], K = Array.from({ length: CN }, (_, i) => { const u = rnd() * 2 - 1, a = rnd() * 6.28, r = 0.55 + 0.5 * Math.sqrt(rnd()), w = Math.sqrt(1 - u * u), l = LP[i % 8], q = 0.8 + 0.25 * rnd(); return [r * w * Math.cos(a), r * u, r * w * Math.sin(a), rnd(), 0.75 + rnd() * 0.9, l[0] + l[3] * q * w * Math.cos(a), l[1] + l[3] * q * u, l[2] + l[3] * q * w * Math.sin(a)]; }); cl.frustumCulled = false; cl.castShadow = true; s.scene.add(cl);
    const om = mat(0xe07a1f), ex = [0, 1, 2, 3, 4, 5].map(i => { const g = new THREE.Group(), a = add(s, new THREE.CylinderGeometry(0.035, 0.035, 0.26, 10), om, [0, 0.13, 0], g), b = add(s, new THREE.ConeGeometry(0.1, 0.2, 16), om, [0, 0.34, 0], g); a.castShadow = b.castShadow = false; g.rotation.z = i * PI / 3 + PI / 6; pc.add(g); return g; });
    const L0 = s.label('', [0, 0, 0], { acc: true, pri: 3 }), L1 = s.label('', [0, 0, 0], { pri: 2 }), c = new THREE.Color(), L2 = s.label('気圧が高い', [-3.0, 1.45, 0.4]), L3 = s.label('気圧が低い', [-2.7, 4.35, 0]); let z = 0;
    return (t, dt) => {
      const k = s.step, g = ZT[k], d = g - z; z += Math.sign(d) * Math.min(Math.abs(d), dt * 520 * clamp(Math.abs(d) / 260 + 0.06)); const y = YZ(z), r = 0.64 + 0.44 * (z / 1750), T = Tmp(z), cloud = sm(1060, 1160, z), more = sm(1150, 1750, z), h = clamp((T - 9) / 16);
      pc.position.set(0, y + 0.03 * Math.sin(t * 1.3), 0); sh.scale.setScalar(r); heat(h, c); sm_.color.copy(c).lerp(new THREE.Color(0xffffff), 0.35); sm_.opacity = 0.34 * (1 - cloud * 0.7) * (1 - more); I.forEach((q, i) => { const w = 0.07, p = clamp(1 - cloud * 1.1); M4.makeScale(p, p, p); M4.setPosition((q[0] + w * Math.sin(t * 3.1 + q[3])) * r, (q[1] + w * Math.sin(t * 2.7 + q[3] * 2)) * r, (q[2] + w * Math.sin(t * 2.9 + q[3] * 3)) * r); im.setMatrixAt(i, M4); }); im.instanceMatrix.needsUpdate = true; im.material.color.copy(c);
      const bY = YZ(1087); cl.visible = cloud > 0.01; if (cl.visible) { K.forEach((q, i) => { let py = lerp(y + q[1] * r * 1.02, bY + q[6], more); const px = lerp(q[0] * r * 1.06, q[5], more); let v = sm(q[3] * 0.75, q[3] * 0.75 + 0.25, cloud) * (0.55 + 0.45 * more) * q[4]; if (py < bY) { py = bY + 0.06 * q[3]; v *= more > 0.05 ? 0.9 : 0.55; } M4.makeScale(v, v, v); M4.setPosition(px + 0.02 * Math.sin(t + i), py, lerp(q[2] * r, q[7], more)); cl.setMatrixAt(i, M4); }); cl.instanceMatrix.needsUpdate = true; }
      A.forEach((q, i) => { let x = q[0] + 0.06 * Math.sin(t * 1.7 + q[3]), py = q[1] + 0.06 * Math.sin(t * 1.4 + q[3] * 2), zz = q[2]; const dx = x, dy = py - y, D = Math.hypot(dx, dy, zz), rr = r + 0.09; if (D < rr) { const f = rr / Math.max(D, 0.05); x = dx * f; py = y + dy * f; zz *= f; } const v = py < 0.03 ? 0.001 : 1; M4.makeScale(v, v, v); M4.setPosition(x, py, zz); am.setMatrixAt(i, M4); }); am.instanceMatrix.needsUpdate = true;
      const mv = Math.abs(d) > 25 && k > 0; ex.forEach((o, i) => { const a = o.rotation.z; o.position.set(-Math.sin(a) * (r + 0.05), Math.cos(a) * (r + 0.05), 0); const w = (k === 1 ? 1 : mv ? 0.8 : 0) * (0.85 + 0.15 * Math.sin(t * 5)); o.scale.setScalar(Math.max(0.001, w)); o.visible = w > 0.01; });
      bs.material.opacity = 0.42 * sm(500, 1000, z); L0.set('約' + Math.round(T) + '℃'); L0.at(cloud > 0.5 ? 0.1 : r + 0.62, cloud > 0.5 ? y - r - 0.42 : y - 0.12, 0.2); L1.set(cloud > 0.5 ? (k === 3 ? '水のつぶがふえる' : '水のつぶ＝雲') : k === 0 ? '空気のかたまり' : 'ふくらむ'); L1.at(cloud > 0.5 ? -2.2 : 0, cloud > 0.5 ? y + 0.45 : y + r + (k === 1 ? 0.42 : 0.12), 0); L2.show = k < 2; L3.show = k === 1;
    };
  },
});
