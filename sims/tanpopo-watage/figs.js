// たんぽぽの綿毛：解説の3D図解。綿毛のすぐ上にできる、輪の形の空気のうず
import { THREE, figure, add, mat } from '../../assets/three/fig3d.js';
const R = Math.random, cl = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x)), V = (x, y, z = 0) => new THREE.Vector3(x, y, z);
const RP = 1.35, YC = 1.05, RC = 0.74, RM = 0.36;                                        // 毛のかさの半径、うずの高さ・輪の半径・太さ（模式）
figure('fig3d-1', {
  bg: 0x2c5f80, size: 6, fov: 30, hemi: 1.6, sunI: 2.0, swing: 0.14, phMin: -0.2, shadows: false, auto: 8, cam: { tgt: [0, 0.1, 0], dist: 11.2, th: 0.3, ph: 0.14 },
  steps: [
    { b: '空気の流れ', note: '綿毛といっしょに落ちながら見ると、空気は下から上へ流れて見えます。空気の一部は、毛と毛のあいだを通りぬけます。', cam: { tgt: [0, 0.1, 0], dist: 11.2, th: 0.3, ph: 0.14 } },
    { b: '輪のうず', note: '通りぬけた空気のおかげで、綿毛のすぐ上に、くるくる回る空気のうずができます。綿毛にはくっつかず、少しはなれてとどまります。', cam: { tgt: [0, 0.65, 0], dist: 7.9, th: 0.12, ph: 0.16 } },
    { b: '上から見る', note: 'うずは、ドーナツのような輪の形です。このうずのおかげで抵抗が大きくなり、ゆっくり落ちると考えられています。', cam: { tgt: [0, 0.75, 0], dist: 7.6, th: 0.3, ph: 1.28 } },
  ],
  build(s) {
    const g = new THREE.Group(); s.scene.add(g); const M = new THREE.Matrix4(), Q = new THREE.Quaternion(), up = V(0, 1, 0), p = V(0, 0), sc = V(1, 1, 1);
    // 毛（かさ）・柄・実
    const nf = 100, hair = new THREE.InstancedMesh(new THREE.CylinderGeometry(0.006, 0.013, 1, 5), mat(0xffffff, { emissive: 0xffffff, emissiveIntensity: 0.35, transparent: true }), nf); for (let i = 0; i < nf; i++) { const a = i * 2.39996, e = 0.06 + (i % 5) * 0.075, l = RP * (0.93 + 0.1 * R()), d = V(Math.cos(a) * Math.cos(e), Math.sin(e), Math.sin(a) * Math.cos(e)); Q.setFromUnitVectors(up, d); M.compose(p.copy(d).multiplyScalar(l / 2), Q, sc.set(1, l, 1)); hair.setMatrixAt(i, M); } hair.frustumCulled = false; g.add(hair);
    const st = add(s, new THREE.CylinderGeometry(0.022, 0.03, 2.0, 12), mat(0xe9e2c8), [0, -1.0, 0], g); st.castShadow = false; const pf = []; for (let i = 0; i <= 20; i++) { const u = i / 20; pf.push(new THREE.Vector2(0.02 + 0.13 * Math.pow(Math.sin(Math.PI * Math.pow(u, 0.8)), 0.8), -u * 0.8)); } const nut = add(s, new THREE.LatheGeometry(pf, 9), mat(0xa9824e, { roughness: 0.9, flatShading: true }), [0, -1.98, 0], g); nut.castShadow = false;
    // 下から上への流れ：うずの外側をまわって通りすぎる
    const n = 330, fl = new THREE.InstancedMesh(new THREE.CylinderGeometry(0.017, 0.017, 0.2, 6), new THREE.MeshBasicMaterial({ color: 0x9fdcff, toneMapped: false, transparent: true, opacity: 0.9 }), n), F = Array.from({ length: n }, (_, i) => ({ a: R() * 6.283, r: i < n * 0.45 ? Math.sqrt(R()) * RP * 0.95 : RP * 1.02 + R() * 1.0, y: -3 + R() * 6.4 })); fl.frustumCulled = false; s.scene.add(fl); const cI = new THREE.Color(0xffffff), cO = new THREE.Color(0x7cc8f2); F.forEach((o, i) => fl.setColorAt(i, o.r < RP ? cI : cO));
    const rho = (r0, y, k) => { const b = 1.22 * k * Math.exp(-Math.pow((y - YC) / 0.72, 2)), w = r0 < RP ? 1 : 0.8; return Math.sqrt(r0 * r0 * (1 - 0.35 * k * Math.exp(-Math.pow((y - YC) / 0.8, 2)) * (r0 < RP ? 1 : 0)) + b * b * w); };
    // 輪のうず：外側が上へ、内側が下へ回る
    const nv = 230, vo = new THREE.InstancedMesh(new THREE.SphereGeometry(0.036, 10, 8), new THREE.MeshBasicMaterial({ color: 0xffc23d, toneMapped: false }), nv), W = Array.from({ length: nv }, () => ({ a: R() * 6.283, k: R() * 6.283, r: RM * (0.45 + 0.55 * R()) })); vo.frustumCulled = false; s.scene.add(vo);
    const tor = new THREE.Mesh(new THREE.TorusGeometry(RC, RM, 26, 90), new THREE.MeshStandardMaterial({ color: 0xffb63a, transparent: true, opacity: 0, roughness: 0.6, depthWrite: false, emissive: 0xff9a1f, emissiveIntensity: 0.3 })); tor.rotation.x = Math.PI / 2; tor.position.y = YC; s.scene.add(tor);
    // うずの回る向き（切り口の矢印：外側が上へ、内側が下へ）
    const am = new THREE.MeshBasicMaterial({ color: 0xff5a36, toneMapped: false }), spin = [1, -1].map(e => { const o = new THREE.Group(), q = new THREE.Group(), r = RM; o.position.set(e * RC, YC, 0); o.scale.x = e; o.add(q); q.add(new THREE.Mesh(new THREE.TorusGeometry(r, 0.045, 10, 40, 4.6), am)); const c = new THREE.Mesh(new THREE.ConeGeometry(0.13, 0.28, 14), am); c.position.set(Math.cos(4.6) * r, Math.sin(4.6) * r, 0); c.rotation.z = 4.6; q.add(c); s.scene.add(o); o.userData.q = q; return o; });
    const l1 = s.label('冠毛（かんもう）', [1.9, 0.0, 0.4], { pri: 1 }), l2 = s.label('実', [0.45, -2.75, 0], {}), l3 = s.label('毛のあいだを通る空気', [0, 1.0, 0.6], { dk: true }), l4 = s.label('輪の形のうず', [0, YC + 0.62, 0], { acc: true }), l5 = s.label('少しはなれている', [1.75, 0.38, 0], { dk: true }); let v = 0; const q = V(0, 0);
    return (t, dt) => {
      const i = s.step, k = Math.min(1, dt * 1.8 + (dt ? 0 : 1)); v += ((i ? 1 : 0) - v) * k; const sw = Math.sin(t * 0.8) * 0.02; g.rotation.set(sw, t * 0.05, Math.cos(t * 0.7) * 0.02);
      const vk = 0.25 + 0.75 * v; fl.material.opacity = i === 2 ? 0.35 : 0.85; F.forEach((o, j) => { const inn = o.r < RP, near = Math.exp(-Math.pow((o.y - 0.2) / 0.6, 2)), sp = 1.25 * (inn ? 1 - 0.5 * near : 1.06); o.y += dt * sp; if (o.y > 3.4) o.y -= 6.4; const r = rho(o.r, o.y, vk), r2 = rho(o.r, o.y + 0.1, vk), z = Math.min(1, (o.y + 3) * 2, (3.4 - o.y) * 1.5); q.set((r2 - r) * Math.cos(o.a), 0.1, (r2 - r) * Math.sin(o.a)).normalize(); Q.setFromUnitVectors(up, q); M.compose(p.set(r * Math.cos(o.a), o.y, r * Math.sin(o.a)), Q, sc.setScalar(Math.max(0.0001, z))); fl.setMatrixAt(j, M); }); fl.instanceMatrix.needsUpdate = true;
      vo.visible = tor.visible = v > 0.03; tor.material.opacity = (i === 2 ? 0.42 : 0.2) * v; hair.material.opacity += ((i === 2 ? 0.3 : 1) - hair.material.opacity) * k; spin.forEach(o => { o.visible = i === 1 && v > 0.4; o.userData.q.rotation.z = t * 1.8; }); W.forEach((o, j) => { const f = o.k + t * 2.1 * (1.35 - o.r / RM * 0.5), r = RC + o.r * Math.cos(f), z = Math.max(0.0001, v); M.makeScale(z, z, z); M.setPosition(r * Math.cos(o.a), YC + o.r * Math.sin(f), r * Math.sin(o.a)); vo.setMatrixAt(j, M); }); vo.instanceMatrix.needsUpdate = true; vo.count = i === 1 ? 130 : nv; if (i === 2) l4.at(-0.55, YC, -1.75); else l4.at(0, YC + 0.62, 0);
      l1.show = i === 0; l2.show = i === 0; l3.show = i === 0; l4.show = i > 0; l5.show = i === 1;
    };
  },
});
