// 潮：解説の3D図解（①月の位置を動かすと大潮と小潮が入れかわる ②地球が回るので1日に2回ずつ満ち引きする）
import { THREE, figure, add, mat } from '../../assets/three/fig3d.js';
import { arrow, line } from '../../assets/three/anim3d.js';
import { earth, sunBall, moon } from '../../assets/three/kit3d.js';
const TAU = Math.PI * 2, cl = x => Math.max(0, Math.min(1, x)), S = 0.46;            // S＝太陽の起潮力（月を1とする・図2と同じ）
const P2 = c => 1.5 * c * c - 0.5;
// 海面のふくらみ（起潮力の形。大きく誇張）。set(月の向き, 太陽の向き or null)
function sea(s, R, amp, op = 0.42) {
  const g = new THREE.SphereGeometry(1, 72, 48), base = g.attributes.position.clone(), m = new THREE.Mesh(g, mat(0x4aa7e0, { transparent: true, opacity: op, roughness: 0.15, depthWrite: false })); s.scene.add(m); const v = new THREE.Vector3();
  m.userData.r = (n, a, b) => R * (1 + amp * (P2(n.dot(a)) + (b ? S * P2(n.dot(b)) : 0)));
  m.userData.set = (a, b) => { const p = g.attributes.position; for (let i = 0; i < p.count; i++) { v.fromBufferAttribute(base, i).normalize(); const r = m.userData.r(v, a, b); p.setXYZ(i, v.x * r, v.y * r, v.z * r); } p.needsUpdate = true; g.computeVertexNormals(); }; return m;
}
const stars = (s, n = 260) => { const p = new Float32Array(n * 3), v = new THREE.Vector3(); for (let i = 0; i < n; i++) { v.set(Math.random() - 0.5, Math.random() - 0.5, Math.random() - 0.5).normalize().multiplyScalar(60); p.set([v.x, v.y, v.z], i * 3); } const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(p, 3)); s.scene.add(new THREE.Points(g, new THREE.PointsMaterial({ color: 0xbfd0e6, size: 0.22, transparent: true, opacity: 0.8 }))); };

figure('fig3d-1', {
  bg: 0x0a1222, size: 7, fov: 30, hemi: 0.45, sunI: 3, swing: 0.05, phMin: 0.1, shadows: false, cam: { tgt: [-0.35, 0, 0], dist: 12.6, th: 0, ph: 0.85 },
  ctl: [{ id: 'd', label: '新月からの日数', min: 0, max: 29.5, step: 0.5, val: 0, fmt: v => Math.round(v) + '日' }],
  build(s) {
    stars(s); s.sun.position.set(-20, 1.5, 0); const sun = sunBall({ r: 1.05 }); sun.position.set(-4.95, 0, 0); s.scene.add(sun);
    const e = earth({ r: 1 }); s.scene.add(e); const w = sea(s, 1.3, 0.2, 0.5), OR = 2.95, mo = moon({ r: 0.32 }); s.scene.add(mo); s.scene.add(line(Array.from({ length: 90 }, (_, i) => [Math.cos(i / 90 * TAU) * OR, 0, Math.sin(i / 90 * TAU) * OR]), 0x7f93b3, { loop: true, opacity: 0.6 }));
    const am = arrow(0xf4f0e4, 0.055), as = arrow(0xffc447, 0.055); s.scene.add(am, as);
    // 干満の差のものさし（右）
    const GX = 4.05, gz = 0, G = new THREE.Group(); G.position.set(GX, 0, 0); s.scene.add(G); add(s, new THREE.CylinderGeometry(0.3, 0.3, 2.5, 30, 1, true), mat(0xffffff, { transparent: true, opacity: 0.16, depthWrite: false, side: THREE.DoubleSide }), [0, 0, 0], G); const bar = add(s, new THREE.CylinderGeometry(0.27, 0.27, 1, 30), new THREE.MeshBasicMaterial({ color: 0x4ab4f0, toneMapped: false }), [0, 0, 0], G);
    const lm = s.label('月', [0, 0, 0], { acc: true, pri: 2 }), ls = s.label('太陽', [-4.6, 0.9, 0], { dk: true }), lt = s.label('', [0, 0, -1.9], { acc: true, pri: 3 }), lg = s.label('満ち引きの差', [GX - 0.1, 0, 2.0], { dk: true });
    const A = new THREE.Vector3(), B = new THREE.Vector3(-1, 0, 0); let d = 0, auto = !s.reduced; const inp = s.box.querySelector('input'), out = s.box.querySelector('.fig3d-ctl b'); s.onCtl = () => { auto = false; };
    return (t, dt) => {
      if (auto) { d = (t * 1.7) % 29.5; inp.value = d; out.textContent = Math.round(d) + '日'; } else { let g = s.v.d - d; d += g * Math.min(1, dt * 6 + (dt ? 0 : 1)); }
      const a = d / 29.53 * TAU; A.set(-Math.cos(a), 0, Math.sin(a)); mo.position.copy(A).multiplyScalar(OR); w.userData.set(A, B); e.rotation.y = t * 0.9;
      am.set(A.clone().multiplyScalar(OR - 0.45), A.clone().multiplyScalar(OR - 1.05)); as.set([-3.7, 0, 0], [-3.7 + 0.75, 0, 0]); as.visible = Math.abs(d - 0) > 1.6 && Math.abs(d - 29.5) > 1.6;
      const c2 = Math.cos(2 * a), rg = Math.sqrt(1 + S * S + 2 * S * c2); bar.scale.y = 1.5 * rg; G.quaternion.copy(s.camera.quaternion);                                  // 月と太陽の力を合わせた満ち引きの大きさ
      const q = ((d % 29.53) + 29.53) % 29.53, near = x => Math.min(Math.abs(q - x), 29.53 - Math.abs(q - x)) < 1.9; lm.set(near(0) ? '新月' : near(7.4) ? '上弦の月' : near(14.8) ? '満月' : near(22.1) ? '下弦の月' : '月'); lm.at(mo.position.x, 0.42, mo.position.z);
      lt.set(near(0) || near(14.8) ? '大潮：力が重なる' : near(7.4) || near(22.1) ? '小潮：力が打ち消し合う' : '大潮と小潮のあいだ'); lt.at(A.z < -0.45 ? -0.5 : 0.6, 0, A.z < -0.45 ? 2.7 : -2.55);
    };
  },
});

figure('fig3d-2', {
  bg: 0x0a1222, size: 6, fov: 30, hemi: 1.0, sunI: 2.2, swing: 0.05, phMin: 0.1, shadows: false, cam: { tgt: [0.95, 0, 0], dist: 10.3, th: 0, ph: 1.2 }, auto: 5,
  steps: [
    { b: '満潮', note: '海面は、月の側と、その反対側の2か所でもり上がります。船のいる港は、いま月の側です。' },
    { b: '干潮', note: '地球が回って、港がもり上がりからはずれました。海面が下がって、干潮になります。' },
    { b: 'また満潮', note: 'さらに回ると、反対側のもり上がりに入ります。月と反対の側でも満潮になります。' },
    { b: 'また干潮', note: 'もう一度下がって、ひと回り。だから多くの場所で、満潮と干潮が1日に2回ずつあります。' },
  ],
  build(s) {
    stars(s); s.sun.position.set(-4, 9, 6); const R = 1.55, e = earth({ r: R }); s.scene.add(e); const w = sea(s, 1.92, 0.15, 0.55), M = new THREE.Vector3(1, 0, 0); w.userData.set(M, null); const mo = moon({ r: 0.42 }); mo.position.set(4.3, 0, 0); s.scene.add(mo); const ar = arrow(0xf4f0e4, 0.06); ar.set([3.05, 0, 0], [3.7, 0, 0]); s.scene.add(ar);
    // 港：赤い目もりの柱と船（地球といっしょに回る）
    const port = new THREE.Group(); s.scene.add(port); for (let i = 0; i < 7; i++) add(s, new THREE.CylinderGeometry(0.06, 0.06, 0.12, 16), i % 2 ? 0xffffff : 0xe04a3a, [0.0, R + 0.06 + i * 0.12, 0], port); const pier = add(s, new THREE.BoxGeometry(0.5, 0.1, 0.34), 0xa97c50, [0, R + 0.02, 0], port);
    const bo = new THREE.Group(); port.add(bo); const h = add(s, new THREE.SphereGeometry(0.24, 24, 12, 0, TAU, Math.PI / 2, Math.PI / 2), mat(0xf6f3ea, { side: THREE.DoubleSide }), [0, 0.07, 0], bo); h.scale.set(1.3, 0.75, 0.75); add(s, new THREE.CylinderGeometry(0.24, 0.24, 0.02, 24), 0xd8c7a6, [0, 0.07, 0], bo).scale.set(1.3, 1, 0.75); add(s, new THREE.BoxGeometry(0.2, 0.18, 0.16), 0xe04a3a, [0, 0.17, 0], bo);
    const lt = s.label('', [0, 0, 0], { acc: true, pri: 3 }); s.label('月', [4.3, 0.5, 0], { dk: true }); s.label('月の側', [2.35, 0, 1.3], { dk: true }); s.label('反対側', [-2.3, 0, 1.3], { dk: true }); s.label('地球の自転', [0, 1.6, 0.25], { dk: true }); const rot = new THREE.Group(), ym = new THREE.MeshBasicMaterial({ color: 0xffd45a, toneMapped: false }); rot.position.y = 1.62; s.scene.add(rot); const arc = new THREE.Mesh(new THREE.TorusGeometry(0.86, 0.035, 10, 60, 4.6), ym); arc.rotation.x = -Math.PI / 2; rot.add(arc); const hd = new THREE.Mesh(new THREE.ConeGeometry(0.12, 0.3, 16), ym); hd.position.set(0.86 * Math.cos(4.6), 0, -0.86 * Math.sin(4.6)); hd.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), new THREE.Vector3(-Math.sin(4.6), 0, -Math.cos(4.6))); rot.add(hd);
    let a = 0; const n = new THREE.Vector3(); s.onStep = i => { if (!i) a = a % TAU > 0.1 ? (a % TAU) - TAU : a; };
    return (t, dt) => {
      const g = s.step * Math.PI / 2, m = Math.min(Math.abs(g - a), dt * 1.05 + (dt ? 0 : 9)); a += Math.sign(g - a) * m; n.set(Math.cos(a), 0, -Math.sin(a));                                         // 北から見て左回り
      port.rotation.set(0, a, -Math.PI / 2, 'YXZ'); e.rotation.y = a; const r = w.userData.r(n, M, null); bo.position.set(0.0, r + 0.0, 0.42); bo.rotation.z = 0.06 * Math.sin(t * 2); const k = (r / 1.92 - (1 - 0.075)) / 0.225; lt.set(k > 0.72 ? '満潮：海面が高い' : k < 0.28 ? '干潮：海面が低い' : k > 0.5 ? '海面が高め' : '海面が低め'); const z = -n.z > 0.5 ? 1 : 0; lt.at(n.x * 2.0 * (z ? 1 : 1) + (Math.abs(n.x) > 0.5 ? 0.0 : 1.5), 0, n.z * 2.5 - (Math.abs(n.x) > 0.5 ? 0.95 : 0)); rot.rotation.y = t * 0.35;
    };
  },
});
