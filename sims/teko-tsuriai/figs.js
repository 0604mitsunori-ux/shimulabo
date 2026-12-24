// てこ：解説の3D図解（①道具の支点・力点・作用点 ②支点から力点までのきょりと、手の力）
import { THREE, figure, ground, add, mat } from '../../assets/three/fig3d.js';
import { arrow } from '../../assets/three/anim3d.js';
import { person, rbox } from '../../assets/three/kit3d.js';
const cl = x => Math.max(0, Math.min(1, x)), io = x => { x = cl(x); return x * x * (3 - 2 * x); }, steel = () => mat(0xaeb9c4, { metalness: 0.45, roughness: 0.35 });
const COL = { s: 0x2b3a4a, r: 0x1f7f95, a: 0xd6453b };       // 支点・力点・作用点
const loopK = (t, P = 3.4) => { const p = (t / P) % 1; return p < 0.18 ? 0 : p < 0.6 ? io((p - 0.18) / 0.42) : p < 0.82 ? 1 : 1 - io((p - 0.82) / 0.18); };   // 止まる→動く→止まる→もどる
const dot = (g, color, x, y, z, r = 0.12) => { const m = new THREE.Mesh(new THREE.SphereGeometry(r, 22, 16), new THREE.MeshBasicMaterial({ color, toneMapped: false })); m.position.set(x, y, z); g.add(m); return m; };
const bar = (pts, r) => { const m = new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts.map(p => new THREE.Vector3(...p))), 70, r, 14), steel()); m.castShadow = m.receiveShadow = true; return m; };

figure('fig3d-1', {
  bg: 0xf3ece0, fov: 32, size: 6, swing: 0.13, phMin: -0.05, cam: { tgt: [0.3, 1.5, 0], dist: 9.5, th: 0.3, ph: 0.2 }, auto: 7,
  steps: [
    { b: 'くぎぬき', note: '支点が真ん中。長い柄のはしをおすと、板にあたった支点を中心に回って、くぎが上がります。', cam: { tgt: [0.6, 1.45, 0], dist: 7.4, th: 0.28, ph: 0.2 } },
    { b: 'せんぬき', note: '作用点が真ん中。王冠の上にあたる先が支点になり、手を上げると、王冠のふちが持ち上がります。', cam: { tgt: [1.05, 1.95, 0], dist: 7.9, th: 0.28, ph: 0.12 } },
    { b: 'ピンセット', note: '力点が真ん中。根もとが支点です。指でおさえる力より、先ではさむ力のほうが小さくなります。', cam: { tgt: [0, 1.35, 0], dist: 7.1, th: 0.28, ph: 0.26 } },
  ],
  build(s) {
    ground(s, { r: 5.4, color: 0xe9dcc6, edge: 0xd2bf9f }); const G = [0, 1, 2].map(() => { const g = new THREE.Group(); s.scene.add(g); return g; }), wood = mat(0xc99a62, { roughness: 0.7 });
    // ①くぎぬき：支点＝板にあたる曲がり角（原点で回す）
    add(s, rbox(4.4, 0.42, 1.7, 0.05), wood, [-0.2, 0.21, 0], G[0]); const by = 0.42, k1 = new THREE.Group(); k1.position.set(0, by, 0); G[0].add(k1);
    k1.add(bar([[-0.92, 0.17, 0], [-0.6, 0.13, 0], [-0.22, 0.1, 0], [0.08, 0.2, 0], [0.3, 0.55, 0], [0.75, 1.5, 0], [1.25, 2.55, 0]], 0.1)); add(s, rbox(0.3, 0.07, 0.36, 0.03), steel(), [-0.86, 0.16, 0], k1); const grip = add(s, new THREE.CylinderGeometry(0.15, 0.15, 0.85, 20), 0xc0453a, [1.08, 2.2, 0], k1); grip.rotation.z = -0.446;
    const nail = new THREE.Group(); G[0].add(nail); add(s, new THREE.CylinderGeometry(0.06, 0.04, 0.95, 14), mat(0x55606c, { metalness: 0.4, roughness: 0.4 }), [0, -0.3, 0], nail); add(s, new THREE.CylinderGeometry(0.2, 0.2, 0.07, 24), mat(0x55606c, { metalness: 0.4, roughness: 0.4 }), [0, 0.2, 0], nail);
    // ②せんぬき：支点＝王冠の上にあたる先、作用点＝ふちにかかるつめ
    const bt = 2.45; { const p = [[0, 0], [0.6, 0], [0.66, 0.06], [0.66, 0.95], [0.62, 1.15], [0.5, 1.4], [0.38, 1.62], [0.335, 1.85], [0.32, 2.25], [0.36, 2.29], [0.36, 2.37], [0, 2.37]].map(q => new THREE.Vector2(...q)); const b = add(s, new THREE.LatheGeometry(p, 44), mat(0x7a4a22, { roughness: 0.15, transparent: true, opacity: 0.88 }), [0, 0, 0], G[1]); b.castShadow = true; }
    const capG = new THREE.Group(); capG.position.set(-0.42, bt - 0.12, 0); G[1].add(capG); add(s, new THREE.CylinderGeometry(0.4, 0.44, 0.17, 21), mat(0xd9a02c, { metalness: 0.4, roughness: 0.35 }), [0.42, 0.09, 0], capG);
    const k2 = new THREE.Group(); k2.position.set(-0.22, bt + 0.06, 0); G[1].add(k2); add(s, rbox(3.7, 0.12, 0.56, 0.05), steel(), [1.6, 0.17, 0], k2); add(s, rbox(0.14, 0.2, 0.5, 0.04), steel(), [0, 0.09, 0], k2); add(s, rbox(0.1, 0.46, 0.5, 0.03), steel(), [0.84, -0.02, 0], k2); add(s, rbox(0.26, 0.08, 0.5, 0.03), steel(), [0.74, -0.24, 0], k2); add(s, rbox(1.5, 0.24, 0.62, 0.08), 0x2f7f95, [2.7, 0.17, 0], k2);
    // ③ピンセット：支点＝根もと。上下のうでが閉じる
    const py = 1.35, arms = [1, -1].map(d => { const a = new THREE.Group(); a.position.set(-2.3, py, 0); G[2].add(a); const sh = new THREE.Shape([[0, 0.02], [0.4, 0.1], [2.3, 0.2], [3.6, 0.13], [4.5, 0.0], [4.5, -0.05], [3.6, 0.03], [2.3, 0.08], [0.4, 0.0], [0, -0.05]].map(q => new THREE.Vector2(q[0], q[1] * d))), m = add(s, new THREE.ExtrudeGeometry(sh, { depth: 0.36, bevelEnabled: true, bevelSize: 0.02, bevelThickness: 0.02, bevelSegments: 2 }), steel(), [0, 0, -0.18], a); m.castShadow = true; return a; }); add(s, rbox(0.36, 0.2, 0.42, 0.05), 0x8a97a5, [-2.36, py, 0], G[2]); const seed = add(s, new THREE.SphereGeometry(0.15, 24, 18), 0x5aa84f, [2.12, py, 0], G[2]);
    // 印（点・名札・矢印）
    const M = ['s', 'r', 'a'].map(k => dot(s.scene, COL[k], 0, 0, 0, 0.11)), ls = s.label('支点', [0, 0, 0], { dk: true, pri: 3 }), lr = s.label('力点（手の力）', [0, 0, 0], { acc: true, pri: 2 }), la = s.label('作用点', [0, 0, 0], { pri: 4 }), ar = [arrow(COL.r, 0.05), arrow(COL.r, 0.05)], aa = [arrow(COL.a, 0.05), arrow(COL.a, 0.05)]; s.scene.add(...ar, ...aa);
    const v = new THREE.Vector3(), w = (g, x, y, z = 0) => { v.set(x, y, z); return g.localToWorld(v).toArray(); }, off = (p, x, y, z = 0) => [p[0] + x, p[1] + y, p[2] + z], set = (m, L, p, o) => { m.position.set(...p); L.at(p[0] + o[0], p[1] + o[1], p[2] + 0.2); };
    return () => {
      const i = s.step, k = loopK(s.st + 0.3); G.forEach((g, j) => { g.visible = j === i; }); ar[1].visible = aa[1].visible = i === 2;
      if (i === 0) { const a = -0.5 * k; k1.rotation.z = a; k1.updateWorldMatrix(true, true); const c = w(k1, -0.86, 0.16); nail.position.set(c[0], c[1] - 0.12, 0); nail.rotation.z = a * 0.35; const h = w(k1, 1.25, 2.55), d = [Math.cos(a - 0.44), Math.sin(a - 0.44)]; set(M[0], ls, [0.02, by + 0.02, 0.2], [0.25, -0.62]); set(M[1], lr, off(h, 0, 0, 0.12), [-0.35, 0.18]); set(M[2], la, off(c, 0, 0.1, 0.2), [-0.35, 0.62]); ar[0].set(h, off(h, d[0] * 1.0, d[1] * 1.0)); aa[0].set(off(c, 0, 0.16), off(c, -0.05, 0.85)); }
      if (i === 1) { const a = 0.3 * k; k2.rotation.z = a; capG.rotation.z = a * 0.95; k2.updateWorldMatrix(true, true); const c = w(k2, 0.72, -0.2), h = w(k2, 3.1, 0.3), p = w(k2, 0, 0.02); set(M[0], ls, off(p, 0, 0, 0.3), [-0.45, 0.42]); set(M[1], lr, off(h, 0, 0, 0.2), [0, -0.75]); set(M[2], la, off(c, 0, 0, 0.3), [0.62, -0.6]); ar[0].set(h, off(h, -0.1, 0.95)); aa[0].set(off(c, 0, -0.62, 0.32), off(c, 0, -0.04, 0.32)); }
      if (i === 2) { const a = 0.085 - 0.058 * k; arms[0].rotation.z = a; arms[1].rotation.z = -a; arms.forEach(q => q.updateWorldMatrix(true, true)); const u = w(arms[0], 2.3, 0.2), d = w(arms[1], 2.3, -0.2), e = w(arms[0], 4.42, 0.0), f = w(arms[1], 4.42, 0.0); set(M[0], ls, [-2.34, py + 0.02, 0.24], [0, 0.3]); set(M[1], lr, off(u, 0, 0, 0.15), [0, 1.05]); set(M[2], la, [2.12, py, 0.2], [0.55, 0.02]); ar[0].set(off(u, 0, 1.0), off(u, 0, 0.04)); ar[1].set(off(d, 0, -1.0), off(d, 0, -0.04)); aa[0].set(off(e, 0, 0.5), off(e, 0, 0.05)); aa[1].set(off(f, 0, -0.5), off(f, 0, -0.05)); }
    };
  },
});

const FR = { 1: 'の2倍', 2: 'と同じ', 3: 'の3分の2', 4: 'の半分', 5: 'の5分の2', 6: 'の3分の1' };
figure('fig3d-2', {
  bg: 0xe7f0ee, fov: 32, size: 6, swing: 0.1, phMin: 0, cam: { tgt: [1.1, 1.3, 0], dist: 8.7, th: 0.05, ph: 0.16 },
  ctl: [{ id: 'd', label: '支点から力点（手）までのきょり', min: 1, max: 6, step: 1, val: 4, fmt: v => v + 'つ分' }],
  build(s) {
    ground(s, { r: 5.6, color: 0xd9e4da, edge: 0xbccdbf }); const U = 0.6, H = 1.28, wood = mat(0xb98752, { roughness: 0.6 });
    for (const x of [-1, 1]) for (const z of [-1, 1]) { const l = add(s, new THREE.CylinderGeometry(0.045, 0.055, 1.36, 14), 0x50616e, [x * 0.17, H / 2 - 0.02, z * 0.2]); l.rotation.z = x * 0.26; l.rotation.x = -z * 0.16; } const ax = add(s, new THREE.CylinderGeometry(0.07, 0.07, 0.6, 20), 0x2b3a4a, [0, H - 0.05, 0]); ax.rotation.x = Math.PI / 2;
    const pole = new THREE.Group(); pole.position.set(0, H, 0); s.scene.add(pole); const p = add(s, new THREE.CylinderGeometry(0.065, 0.065, U * 8.9, 20), wood, [U * 2, 0.04, 0], pole); p.rotation.z = Math.PI / 2; for (let i = -2; i <= 6; i++) { if (!i) continue; const r = add(s, new THREE.TorusGeometry(0.07, 0.016, 8, 24), 0xffffff, [i * U, 0.04, 0], pole); r.rotation.y = Math.PI / 2; }
    // 砂ぶくろ（作用点は2つ分）
    const bag = new THREE.Group(); s.scene.add(bag); const B = add(s, new THREE.SphereGeometry(0.36, 30, 22), mat(0xd8b36a, { roughness: 0.9 }), [0, -0.68, 0], bag); B.scale.set(1, 0.95, 0.9); add(s, new THREE.ConeGeometry(0.17, 0.3, 20), mat(0xd8b36a, { roughness: 0.9 }), [0, -0.3, 0], bag); add(s, new THREE.CylinderGeometry(0.022, 0.022, 0.3, 8), 0x6b5a40, [0, -0.1, 0], bag);
    const man = person({ h: 1.72, shirt: 0xf0b45a }), q = man.userData.part; s.scene.add(man); q.armL.rotation.z = 0.12; q.armR.rotation.z = -0.12;
    const af = arrow(COL.r, 0.07), aw = arrow(COL.a, 0.07); s.scene.add(af, aw); const ds = dot(s.scene, COL.s, 0, H - 0.05, 0.33, 0.08);
    // きょりを表す帯（台の手前）
    const m1 = add(s, rbox(1, 0.05, 0.12, 0.02), COL.a, [-U, 0.04, 1.25]), m2 = add(s, rbox(1, 0.05, 0.12, 0.02), COL.r, [0, 0.04, 1.25]); m1.scale.x = U * 2 - 0.04;
    const L1 = s.label('砂ぶくろ', [-2 * U - 0.82, 0.62, 0]), L2 = s.label('支点', [0, H - 0.78, 0.35], { dk: true }), L3 = s.label('', [0, 0, 0], { acc: true, pri: 3 }), L4 = s.label('2つ分', [-U, s.mobile ? -0.5 : 0.12, 1.25]), L5 = s.label('', [0, 0.12, 1.25]); let d = 4;
    return (t, dt) => {
      d += (s.v.d - d) * Math.min(1, dt * 5); const a = 0.02 * Math.sin(t * 1.3); pole.rotation.z = a; const Y = x => H + 0.04 + x * Math.sin(a), x = d * U, F = 0.8 * 2 / d;
      bag.position.set(-2 * U, Y(-2 * U), 0); const y = Y(x); man.position.set(x, 0, -0.52); q.armL.rotation.x = q.armR.rotation.x = -1.32 + (y - H) * 1.6; q.head.rotation.x = 0.18;
      af.set([x, y + 0.14 + F, 0.24], [x, y + 0.1, 0.24]); aw.set([-2 * U, Y(-2 * U) - 0.5, 0.42], [-2 * U, Y(-2 * U) - 1.27, 0.42]); L3.at(x, y + 0.22 + F, 0.24); L3.set('手の力＝砂ぶくろ' + (FR[Math.round(d)] || '')); m2.scale.x = x - 0.04; m2.position.x = x / 2; L5.at(x / 2 + (d < 1.6 ? 0.95 : 0), d < 1.6 ? -0.12 : s.mobile ? -0.5 : 0.12, 1.25); L5.set(Math.round(d) + 'つ分');
    };
  },
});
