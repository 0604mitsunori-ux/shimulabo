// 体感温度：解説の3D図解（①汗がかわくと熱がにげる・湿度が高いとかわかない ②風が体のまわりのあたたかい空気をはがす）
import { THREE, figure, ground, add, mat } from '../../assets/three/fig3d.js';
import { person, tree } from '../../assets/three/kit3d.js';
const R = Math.random, cl = x => Math.max(0, Math.min(1, x)), mix = (a, b, k) => a + (b - a) * k, V = (x, y, z = 0) => new THREE.Vector3(x, y, z), H = 3.2;
// 体の表面の点と外向き（person({h:3.2}) に合わせた近い形）
function skin() { const q = R(), a = R() * 6.283, c = Math.cos(a), z = Math.sin(a); if (q < 0.24) { const u = Math.acos(1 - 1.75 * R()) , r = 0.3; return { p: V(c * Math.sin(u) * r, 2.9 + Math.cos(u) * r, z * Math.sin(u) * r), n: V(c * Math.sin(u), Math.cos(u), z * Math.sin(u)) }; } if (q < 0.74) return { p: V(c * 0.5, 1.6 + R() * 0.98, z * 0.29), n: V(c, 0.1, z).normalize() }; return { p: V(c * 0.32, 0.15 + R() * 1.4, z * 0.19), n: V(c, 0.05, z).normalize() }; }
function dots(s, n, r, color, glow) { const m = new THREE.InstancedMesh(new THREE.SphereGeometry(r, 9, 7), glow ? new THREE.MeshBasicMaterial({ color, toneMapped: false }) : mat(color, { roughness: 0.15 }), n), M = new THREE.Matrix4(); m.frustumCulled = false; s.scene.add(m); return { m, at(i, x, y, z, k, ky = k) { M.makeScale(k, ky, k); M.setPosition(x, y, z); m.setMatrixAt(i, M); }, done() { m.instanceMatrix.needsUpdate = true; if (m.instanceColor) m.instanceColor.needsUpdate = true; } }; }

// ① 夏：湿度。体感はページと同じ計算式（気温30℃）
figure('fig3d-1', {
  bg: 0xfaecd2, size: 6, fov: 30, swing: 0.12, phMin: 0, cam: { tgt: [0, 1.75, 0], dist: 10.2, th: 0.3, ph: 0.14 },
  ctl: [{ id: 'h', label: '湿度（気温は30℃のまま）', min: 20, max: 100, step: 5, val: 40, fmt: v => v + '%' }],
  build(s) {
    ground(s, { r: 3.9, color: 0xe9d4a4, edge: 0xcdb37c }); for (const [x, z, h] of [[-2.9, -1.2, 1.7], [2.9, -1.4, 1.5]]) { const t = tree({ h }); t.position.set(x, 0, z); s.scene.add(t); }
    const man = person({ h: H, shirt: 0xf3f6f8, pants: 0x4f7ea8 }); s.scene.add(man); const pt = man.userData.part;
    const NS = 90, NE = 150, NV = 240, sw = dots(s, NS, 0.05, 0x3aa5ea), ev = dots(s, NE, 0.06, 0xf26a3a, true), va = dots(s, NV, 0.05, 0x7cc4ee), S = Array.from({ length: NS }, () => ({ ...skin(), f: R() })), E = Array.from({ length: NE }, () => ({ ...skin(), u: R(), v: 0.75 + R() * 0.5 })), A = Array.from({ length: NV }, () => { let x, z; do { x = (R() - 0.5) * 6; z = (R() - 0.5) * 4; } while (Math.hypot(x, z) < 0.75); return { x, y: 0.15 + R() * 3.7, z, f: R() * 6.28 }; });
    const lt = s.label('', [0, 3.85, 0], { acc: true, pri: 3 }), l1 = s.label('', [2.0, 3.1, 0.2]), l2 = s.label('', [-1.9, 0.1, 1.6]); let h = 40;
    return (t, dt) => {
      h += (s.v.h - h) * Math.min(1, dt * 5 + (dt ? 0 : 1)); const w = h / 100, dry = cl((1 - w) * 1.45), T = 30 - (30 - 10) / 2.3 * (0.8 - s.v.h / 100); pt.armL.rotation.z = -0.22 - 0.02 * Math.sin(t * 2); pt.armR.rotation.z = 0.22 + 0.02 * Math.sin(t * 2);
      S.forEach((q, i) => { const on = cl((w * 1.15 - q.f * 0.92) * 5 + 0.25), fall = w > 0.6 ? ((t * 0.12 + q.f) % 1) * 0.55 * (w - 0.6) * 2.5 : 0; sw.at(i, q.p.x + q.n.x * 0.03, q.p.y - fall * 0.5, q.p.z + q.n.z * 0.03, on, on * 1.35); }); sw.done();
      const n = Math.round(NE * dry); ev.m.count = n; for (let i = 0; i < n; i++) { const q = E[i]; q.u = (q.u + dt * 0.3 * q.v) % 1; const d = 0.06 + q.u * 1.15, k = Math.sin(q.u * 3.14); ev.at(i, q.p.x + q.n.x * d + 0.06 * Math.sin(t * 3 + i), q.p.y + q.n.y * d * 0.6 + q.u * 0.75, q.p.z + q.n.z * d, k); } ev.done();
      const m = Math.round(NV * cl(w)); va.m.count = m; for (let i = 0; i < m; i++) { const q = A[i]; va.at(i, q.x + 0.12 * Math.sin(t * 0.7 + q.f), q.y + 0.1 * Math.sin(t * 0.9 + q.f * 2), q.z, 1); } va.done();
      lt.set('体感 約' + T.toFixed(1) + '℃'); l1.set(dry > 0.6 ? '熱がたくさん にげる' : dry > 0.2 ? '熱が 少しにげる' : '熱が にげにくい'); l2.set(w >= 0.75 ? '汗がかわかず 体に残る' : w >= 0.5 ? '汗が かわきにくい' : '汗が どんどんかわく');
    };
  },
});

// ② 冬：風速1m/sごとに約1℃低く感じる（ページの目安）
figure('fig3d-2', {
  bg: 0xd7e4ee, size: 6, fov: 30, swing: 0.1, phMin: 0, cam: { tgt: [0.35, 1.75, 0], dist: 10.2, th: 0.2, ph: 0.14 },
  ctl: [{ id: 'w', label: '風の強さ', min: 0, max: 10, step: 1, val: 1, fmt: v => '風速 ' + v + 'm/s' }],
  build(s) {
    ground(s, { r: 3.9, color: 0xf6fafc, edge: 0xc9d8e2 }); const TR = [[-2.7, -1.5, 1.6], [2.6, -1.7, 1.9]].map(([x, z, h]) => { const t = tree({ h, color: 0x7fa08a }); t.position.set(x, 0, z); s.scene.add(t); return t; });
    const man = person({ h: H, shirt: 0x35618f, pants: 0x3a4149 }); s.scene.add(man); const pt = man.userData.part, neck = add(s, new THREE.TorusGeometry(0.2, 0.085, 12, 30), 0xd8483a, [0, 2.63, 0.02]); neck.rotation.x = Math.PI / 2; const SC = Array.from({ length: 9 }, (_, i) => add(s, new THREE.BoxGeometry(0.17, 0.2, 0.06), i % 2 ? 0xf4e6d8 : 0xd8483a));
    const N = 260, wa = dots(s, N, 0.06, 0xffffff, true), HOT = new THREE.Color(0xff8a3c), CO = new THREE.Color(0x8fb7d8), c = new THREE.Color(), L = Array.from({ length: N }, () => ({ ...skin(), d: 0.07 + R() * 0.42, u: R(), v: 0.75 + R() * 0.5, f: R() * 6.28 })); for (let i = 0; i < N; i++) wa.m.setColorAt(i, HOT);
    const NW = 46, g = new THREE.InstancedMesh(new THREE.CylinderGeometry(0.016, 0.016, 0.75, 6), new THREE.MeshBasicMaterial({ color: 0x5f93bd, transparent: true, opacity: 0.75 }), NW), M = new THREE.Matrix4(), Q = new THREE.Quaternion().setFromAxisAngle(V(0, 0, 1), Math.PI / 2), W = Array.from({ length: NW }, () => ({ y: 0.25 + R() * 3.4, z: (R() - 0.5) * 3.6, u: R() })); g.frustumCulled = false; s.scene.add(g);
    const lt = s.label('', [0.2, 3.8, 0], { acc: true, pri: 3 }), l1 = s.label('', [-1.75, 2.3, 0.5]), l2 = s.label('熱がはこばれる', [2.5, 2.0, 0.4]); let w = 1, ph = 0;
    return (t, dt) => {
      w += (s.v.w - w) * Math.min(1, dt * 4 + (dt ? 0 : 1)); const k = w / 10, st = Math.sqrt(k); ph += dt * (2 + w * 1.3);
      L.forEach((q, i) => { q.u = (q.u + dt * (0.16 + k * 0.85) * q.v) % 1; const keep = 1 - 0.72 * st, d = q.d * keep, u = q.u, go = u * u * 3.4 * st; const side = 1 + 0.4 * u * st; wa.at(i, q.p.x + q.n.x * d + go + 0.03 * Math.sin(t * 2 + q.f), q.p.y + q.n.y * d + u * 0.3 * (1 - st) + 0.1 * st * Math.sin(ph * 0.6 + q.f + go * 2), (q.p.z + q.n.z * d) * side, Math.min(1, u * 8) * (1 - u * (0.25 + 0.75 * st)) * (1 - 0.2 * st)); wa.m.setColorAt(i, c.lerpColors(HOT, CO, cl(u * 1.25 * st))); }); wa.done();
      const n = Math.round(NW * cl(k * 1.1)); g.count = n; for (let i = 0; i < n; i++) { const q = W[i]; q.u = (q.u + dt * (0.12 + k * 0.75)) % 1; const x = mix(-4, 4.4, q.u), near = Math.exp(-((x - 0.1) ** 2) / 0.6); M.compose(V(x, q.y, q.z + Math.sign(q.z || 1) * near * Math.max(0, 0.62 - Math.abs(q.z))), Q, V(1, 0.5 + k * 1.3, 1)); g.setMatrixAt(i, M); } g.instanceMatrix.needsUpdate = true;
      SC.forEach((b, i) => { const a = -1.45 + 1.4 * st + 0.22 * st * Math.sin(ph * 1.6 - i * 0.7), p = i ? SC[i - 1].userData.e : V(0.14, 2.6, 0.24); const e = p.clone().add(V(Math.cos(a) * 0.18, Math.sin(a) * 0.18, 0.01)); b.position.copy(p).lerp(e, 0.5); b.rotation.z = a + Math.PI / 2; b.userData.e = e; });
      TR.forEach((q, i) => { q.rotation.z = -0.12 * k - 0.03 * k * Math.sin(ph + i); }); man.rotation.z = 0.05 * k; pt.armL.rotation.z = -0.1; pt.armR.rotation.z = 0.1;
      const v = s.v.w; lt.set(v ? '気温より 約' + v + '℃低く感じる' : '気温と 同じくらいに感じる'); l1.set(v <= 1 ? 'あたたかい空気の層' : v <= 5 ? '層がうすくなる' : '層がはがされる'); l2.show = v >= 3;
    };
  },
});
