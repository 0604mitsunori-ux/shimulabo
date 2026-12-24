// 台風：解説の3D図解（手前半分を切って、下で集まる→目のまわりで上がる→上で広がる→目の中で下りる、を見せる）。北半球＝上から見て反時計回り
import { THREE, figure, mat, add } from '../../assets/three/fig3d.js';
import { arrow } from '../../assets/three/anim3d.js';
const PI = Math.PI, cl = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x)), mix = (a, b, k) => a + (b - a) * k, sm = x => { x = cl(x); return x * x * (3 - 2 * x); };
let seed = 77; const rnd = () => (seed = seed * 16807 % 2147483647) / 2147483647;
const XZ = (r, a) => [r * Math.cos(a), -r * Math.sin(a)];       // a がふえる向き＝上から見て反時計回り
figure('fig3d-1', {
  bg: 0x9cc7e4, size: 7, fov: 30, hemi: 1.75, sunI: 2.3, swing: 0.08, phMin: 0.03, cam: { tgt: [0, 0.85, 0], dist: 12.2, th: 0.06, ph: 0.4 }, auto: 8,
  steps: [
    { b: '集まる', note: '海の近くの風は、反時計回りのうずをまきながら、中心に向かってふきこみます。あたたかい海から、水蒸気ももらいます。', cam: { tgt: [0, 0.75, 0], dist: 12.2, th: 0.06, ph: 0.46 } },
    { b: '上がる', note: '中心の近くまで来た空気は、目のまわりをいっきに上がります。水蒸気が雲のつぶになるときに出す熱が、台風のエネルギーです。', cam: { tgt: [0, 1.15, 0], dist: 8.6, th: 0.06, ph: 0.24 } },
    { b: '広がる', note: '上がった空気は、上空で外側へふき出します。上から見える大きな雲の広がりは、これです。', cam: { tgt: [0, 1.1, 0], dist: 12.2, th: 0.06, ph: 0.86 } },
    { b: '目の中', note: '目の中では、空気が下りています。空気が下りる所は雲が少なくなるので、風が弱く、青空が見えることもあります。', cam: { tgt: [0, 1.1, 0], dist: 7.2, th: 0.06, ph: 0.3 } },
  ],
  build(s) {
    const sea = add(s, new THREE.CylinderGeometry(4.75, 4.6, 0.5, 90), [mat(0x1f6f9f, { roughness: 0.35 }), mat(0x2f8fc0, { roughness: 0.25 }), mat(0x1f6f9f)], [0, -0.25, 0]); sea.castShadow = false; const eyeSea = add(s, new THREE.CircleGeometry(0.62, 48), new THREE.MeshBasicMaterial({ color: 0x7fd0ee, transparent: true, opacity: 0.65 }), [0, 0.012, 0]); eyeSea.rotation.x = -PI / 2; eyeSea.castShadow = false;
    // 雲のつぶ（目のかべ・うずの帯・上空の広がり）
    const C = []; for (let i = 0; i < 330; i++) { const h = rnd(); C.push({ a: rnd() * 6.283, r: 0.86 + rnd() * 0.3 + h * 0.36, y: 0.24 + h * 1.95, z: 0.2 + rnd() * 0.1, f: 0.85 }); }
    for (let b = 0; b < 3; b++) for (let i = 0; i < 175; i++) { const u = i / 175, r = mix(1.45, 4.2, u), hh = mix(1.45, 0.62, u); C.push({ a: b * 2.094 - 2.05 * Math.log(r) + (rnd() - 0.5) * 0.3 / r, r: r + (rnd() - 0.5) * 0.36, y: 0.25 + rnd() * hh, z: mix(0.25, 0.17, u) + rnd() * 0.08, f: 0.8 }); }
    for (let i = 0; i < 430; i++) { const v = Math.pow(rnd(), 0.8), r = 1.28 + v * 2.55, arm = i % 4 ? (i % 3) * 2.094 - 1.5 * Math.log(r) + (rnd() - 0.5) * (1.9 - v * 1.1) : rnd() * 6.283; C.push({ a: arm, r, y: 2.34 - v * 0.22 + (rnd() - 0.5) * 0.12, z: mix(0.36, 0.2, v) * (0.75 + rnd() * 0.5), f: 0.42, top: 1 }); }
    const N = C.length, im = new THREE.InstancedMesh(new THREE.IcosahedronGeometry(1, 1), mat(0xffffff, { roughness: 1 }), N), M = new THREE.Matrix4(), Q = new THREE.Quaternion(), P = new THREE.Vector3(), V = new THREE.Vector3(), I = new THREE.Quaternion(), K = new THREE.Color(); im.castShadow = im.receiveShadow = true; im.frustumCulled = false; s.scene.add(im); C.forEach((c, i) => { const g = c.top ? 1 : mix(0.62, 1, cl(c.y / 2)); im.setColorAt(i, K.setRGB(g * 0.97, g * 0.985, g)); });
    // 風の矢じり：1本の道＝下で集まる(0〜.5)→上がる(.5〜.72)→上で広がる(.72〜1)
    const path = (u, a0, o) => { if (u < 0.5) { const k = u / 0.5, r = mix(4.5, 0.92, Math.pow(k, 0.85)); o.set(...XZ(r, a0 + 2.6 * Math.log(4.5 / r)), 0.13); return o.set(o.x, 0.13 + 0.0 * k, o.y); } if (u < 0.72) { const k = (u - 0.5) / 0.22, a = a0 + 2.6 * Math.log(4.5 / 0.92) + k * 3.4, r = mix(0.92, 1.35, k * k), p = XZ(r, a); return o.set(p[0], mix(0.13, 2.52, sm(k)), p[1]); } const k = (u - 0.72) / 0.28, r = mix(1.35, 4.3, k), a = a0 + 2.6 * Math.log(4.5 / 0.92) + 3.4 + 0.75 * Math.sin(k * 1.9), p = XZ(r, a); return o.set(p[0], 2.62 - 0.12 * k, p[1]); };
    const AN = 230, ar = new THREE.InstancedMesh(new THREE.ConeGeometry(0.068, 0.27, 9), new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 0.5, emissive: 0x222222 }), AN), as = Array.from({ length: AN }, (_, i) => ({ u: i / AN, a: i * 2.39996 })); ar.frustumCulled = false; s.scene.add(ar); const A = new THREE.Vector3(), B = new THREE.Vector3(), Y = new THREE.Vector3(0, 1, 0), c1 = new THREE.Color(0xffe04a), c2 = new THREE.Color(0xff6a3c), c3 = new THREE.Color(0xf0439a);
    // 海から出る水蒸気
    const VN = 80, vp = new THREE.InstancedMesh(new THREE.SphereGeometry(0.042, 8, 6), new THREE.MeshBasicMaterial({ color: 0xd8f4ff }), VN), vs = Array.from({ length: VN }, () => { const r = 1.3 + Math.sqrt(rnd()) * 2.9, a = -rnd() * PI; return [...XZ(r, a), rnd()]; }); vp.frustumCulled = false; s.scene.add(vp);
    const dn = [-0.26, 0, 0.26].map(() => { const a = arrow(0x2f6fd0, 0.05); s.scene.add(a); return a; }), beam = new THREE.Mesh(new THREE.CylinderGeometry(0.72, 0.6, 2.9, 40, 1, true), new THREE.MeshBasicMaterial({ color: 0xfff1a8, transparent: true, opacity: 0, side: THREE.DoubleSide, depthWrite: false })); beam.position.y = 1.45; s.scene.add(beam);
    const l1 = s.label('反時計回りに ふきこむ', [0.2, 0.1, 3.3], { acc: true }), l2 = s.label('水蒸気', [-2.7, 0.5, 1.6]), l3 = s.label('目のかべ（積乱雲）', [1.55, 1.2, 0.1]), l4 = s.label('いっきに上がる', [-1.3, 1.9, 0.5], { acc: true }), l5 = s.label('外へふき出す', [2.6, 2.75, 0], { acc: true }), l6 = s.label('台風の目', [0, 2.85, 0]), l7 = s.label('下りる空気', [0, 0.72, 0.3], { acc: true }), ON = [[1, 0, 0], [0.25, 1, 0.1], [0, 0.35, 1], [0.12, 0.18, 0]], w = [1, 0, 0]; let rot = 0, cut = 0;
    return (t, dt) => {
      const k = s.step, e = Math.min(1, dt * 3 + (dt ? 0 : 1)); rot += dt * 0.32; cut += ((k === 2 ? 4.6 : 0) - cut) * Math.min(1, dt * 1.7 + (dt ? 0 : 1)); for (let i = 0; i < 3; i++) w[i] += (ON[k][i] - w[i]) * e;
      for (let i = 0; i < N; i++) { const c = C[i], a = c.a + rot, p = XZ(c.r, a), q = cl((0.02 + (c.top || c.r < 1.6 ? cut : 0) - p[1]) / 0.16) * c.z + 1e-4; M.compose(P.set(p[0], c.y, p[1]), I, V.set(q, q * c.f, q)); im.setMatrixAt(i, M); } im.instanceMatrix.needsUpdate = true;
      for (let i = 0; i < AN; i++) { const q = as[i], u = (q.u + t * 0.05) % 1, z = u < 0.5 ? 0 : u < 0.72 ? 1 : 2; path(u, q.a, A); path(Math.min(0.9999, u + 0.004), q.a, B); B.sub(A).normalize(); Q.setFromUnitVectors(Y, B); const sz = (0.12 + w[z] * (z === 1 ? 1.0 : 1.15)) * Math.min(1, Math.min(u, 1 - u) * 22) * (w[z] < 0.06 ? 0 : 1) + 1e-4; M.compose(A, Q, V.set(sz, sz, sz)); ar.setMatrixAt(i, M); ar.setColorAt(i, z === 0 ? c1 : z === 1 ? c2 : c3); } ar.instanceMatrix.needsUpdate = ar.instanceColor.needsUpdate = true;
      vp.visible = k < 2; vs.forEach((q, i) => { const u = (q[2] + t * 0.22) % 1, z = Math.sin(PI * u) + 1e-4; M.makeScale(z, z, z); M.setPosition(q[0], 0.03 + u * 0.75, q[1]); vp.setMatrixAt(i, M); }); vp.instanceMatrix.needsUpdate = true;
      dn.forEach((a, i) => { a.visible = k === 3; const o = (t * 0.32 + i * 0.33) % 1, y = mix(2.35, 1.15, o), x = (i - 1) * 0.3; a.set([x, y, 0.12], [x, y - 0.75, 0.12]); }); beam.material.opacity += ((k === 3 ? 0.2 : 0) - beam.material.opacity) * e;
      l1.show = k === 0; l2.show = k === 0; l3.show = k === 1 || k === 3; l4.show = k === 1; l5.show = k === 2; l6.show = k !== 1; l6.at(0, 2.85, k === 2 ? -1.15 : 0); l7.show = k === 3;
    };
  },
});

// ② 進む向きの右側で風が強いわけ：台風自身の風（反時計回り）＋台風をはこぶまわりの風
figure('fig3d-2', {
  bg: 0x2b7fae, size: 6, fov: 30, hemi: 1.5, sunI: 2.2, swing: 0.05, phMin: 0.3, cam: { tgt: [0, 0, 0], dist: 12.4, th: 0, ph: 0.98 }, auto: 7,
  steps: [
    { b: '台風の風', note: '台風自身の風は、上から見て反時計回り。中心から同じきょりなら、どこでも同じくらいの強さと考えます。' },
    { b: 'はこぶ風', note: '台風は、まわりの風に流されて進みます。この風は、どの場所でも、台風の進む向きにふいています。' },
    { b: '2つを足す', note: '右側では2つの風が同じ向きなので、足し算で強くなります。左側では向きが逆なので、少し弱くなります。', sec: 9 },
  ],
  build(s) {
    const sea = add(s, new THREE.PlaneGeometry(60, 60), mat(0x2f8bbd, { roughness: 0.55 }), [0, -0.3, 0]); sea.rotation.x = -PI / 2; const gl = new THREE.Group(); s.scene.add(gl); for (let i = -12; i <= 12; i++) { const a = add(s, new THREE.BoxGeometry(34, 0.004, 0.025), new THREE.MeshBasicMaterial({ color: 0x6fb6da }), [0, -0.29, i * 1.4], gl); a.castShadow = false; const b = add(s, new THREE.BoxGeometry(0.025, 0.004, 34), new THREE.MeshBasicMaterial({ color: 0x6fb6da }), [i * 1.4, -0.292, 0]); b.castShadow = false; }
    const C = []; for (let b = 0; b < 3; b++) for (let i = 0; i < 230; i++) { const u = Math.pow(i / 230, 0.85), r = mix(0.55, 2.05, u), j = rnd() + rnd() - 1; C.push({ a: b * 2.094 - 1.9 * Math.log(r) + j * 0.62 * (1.15 - u * 0.75), r: r + (rnd() - 0.5) * 0.16, z: mix(0.17, 0.09, u) * (0.7 + rnd() * 0.7) }); } for (let i = 0; i < 170; i++) C.push({ a: rnd() * 6.283, r: 0.4 + rnd() * 0.62, z: 0.12 + rnd() * 0.09 });
    const N = C.length, im = new THREE.InstancedMesh(new THREE.IcosahedronGeometry(1, 1), mat(0xffffff, { roughness: 1 }), N), M = new THREE.Matrix4(); im.castShadow = im.receiveShadow = true; im.frustumCulled = false; s.scene.add(im);
    const n = 12, R = 2.45, W0 = 0.92, W1 = 0.42, INF = 0.35, ar = Array.from({ length: n }, () => { const a = arrow(0xffe04a, 0.065); s.scene.add(a); return a; }), bl = Array.from({ length: n }, () => { const a = arrow(0x9fe6ff, 0.05); s.scene.add(a); return a; }), go = arrow(0xffffff, 0.12); s.scene.add(go);
    const lg = s.label('台風の進む向き', [0, 0.1, -3.15]), l0 = s.label('台風自身の風', [0, 0.1, 2.95], { acc: true }), l1 = s.label('台風をはこぶ風', [0, 0.1, 2.95], { acc: true }), lr = s.label('右側：強い', [3.7, 0.15, 0.2], { acc: true }), ll = s.label('左側：少し弱い', [-3.2, 0.15, 2.0]), cW = new THREE.Color(0xffd84a), cS = new THREE.Color(0xff4d2e), cL = new THREE.Color(0xfff2b8); let rot = 0, own = 1, car = 0, mv = 0;
    return (t, dt) => {
      const k = s.step, e = Math.min(1, dt * 3.2 + (dt ? 0 : 1)); rot += dt * 0.55; own += ((k === 1 ? 0 : 1) - own) * e; car += ((k === 0 ? 0 : 1) - car) * e; mv += dt * 0.7 * car; gl.position.z = mv % 1.4;
      for (let i = 0; i < N; i++) { const c = C[i], p = XZ(c.r, c.a + rot); M.makeScale(c.z, c.z * 0.55, c.z); M.setPosition(p[0], 0, p[1]); im.setMatrixAt(i, M); } im.instanceMatrix.needsUpdate = true;
      for (let i = 0; i < n; i++) { const a = i / n * 2 * PI, [x, z] = XZ(R, a), tx = -Math.sin(a), tz = -Math.cos(a), rx = -Math.cos(a), rz = Math.sin(a), wx = (tx * Math.cos(INF) + rx * Math.sin(INF)) * W0, wz = (tz * Math.cos(INF) + rz * Math.sin(INF)) * W0, vx = wx * own, vz = wz * own - (k === 2 ? W1 * car : 0), L = Math.hypot(vx, vz), b = 0.03 * Math.sin(t * 5 + i); ar[i].visible = own > 0.06; ar[i].set([x - vx * 0.45, 0.12, z - vz * 0.45], [x + vx * (0.6 + b), 0.12, z + vz * (0.6 + b)]); ar[i].mat.color.copy(cW); if (k === 2) ar[i].mat.color.lerp(L > W0 ? cS : cL, cl(Math.abs(L - W0) / 0.32)); bl[i].visible = k === 1 && car > 0.1; bl[i].set([x, 0.1, z + 0.35], [x, 0.1, z + 0.35 - 0.75 * car - b]); }
      const q = 0.08 * Math.sin(t * 3); go.visible = car > 0.3; go.set([0, 0.35, 0.55], [0, 0.35, -1.35 + q]); lg.show = k > 0; l0.show = k === 0; l1.show = k === 1; lr.show = ll.show = k === 2;
    };
  },
});
