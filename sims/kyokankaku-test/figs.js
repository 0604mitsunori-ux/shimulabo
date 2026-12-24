// 共感覚テスト：解説の3D図解。文字を見たとき、脳の「文字の場所」と、となりの「色の場所」がいっしょに働く、という説（Hubbard ほか 2005 など）
import { THREE, figure, mat, add, flow } from '../../assets/three/fig3d.js';
const PI = Math.PI, clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), sm = (a, b, x) => { x = clamp((x - a) / (b - a)); return x * x * (3 - 2 * x); };
// 数字の「7」（厚みのある文字）
const seven = (d = 0.12) => { const p = [[-0.32, 0.46], [0.34, 0.46], [0.34, 0.3], [-0.02, -0.46], [-0.23, -0.46], [0.12, 0.27], [-0.32, 0.27]], g = new THREE.ExtrudeGeometry(new THREE.Shape(p.map(q => new THREE.Vector2(...q))), { depth: d, bevelEnabled: true, bevelThickness: 0.02, bevelSize: 0.02, bevelSegments: 2 }); g.translate(0, 0, -d / 2); return g; };
figure('fig3d-1', {
  bg: 0xf3eee6, size: 6, fov: 30, hemi: 1.8, sunI: 2.1, swing: 0.1, phMin: -0.1,
  cam: { tgt: [-0.85, 0.12, 0], dist: 9.9, th: -0.12, ph: 0.06 }, auto: 7,
  steps: [
    { b: '文字を見る', note: '黒い「7」を見ると、目からの信号は、まず脳のうしろの「見る場所」にとどきます。' },
    { b: '多くの人', note: '次に「文字の場所」が働きます。すぐとなりに「色の場所」がありますが、黒い文字ではあまり働きません。' },
    { b: '共感覚の人', note: '文字の場所が働くと、となりの色の場所もいっしょに働いて、色が浮かぶ――と考えられています（説の1つ）。' },
  ],
  build(s) {
    // 横顔（左を向いた人）
    const V2 = (x, y) => new THREE.Vector2(x, y), sh = new THREE.Shape(); sh.moveTo(1.5, -2.9);
    sh.splineThru([V2(1.42, -1.9), V2(1.62, -1.15), V2(2.2, -0.3), V2(2.42, 0.8), V2(1.95, 1.85), V2(0.9, 2.4), V2(-0.3, 2.36), V2(-1.2, 1.9), V2(-1.62, 1.15), V2(-1.68, 0.62), V2(-1.62, 0.36), V2(-1.86, 0.02), V2(-2.1, -0.3), V2(-1.98, -0.46), V2(-1.74, -0.5), V2(-1.86, -0.72), V2(-1.72, -0.84), V2(-1.8, -1.02), V2(-1.62, -1.18), V2(-1.66, -1.46), V2(-1.4, -1.68), V2(-0.7, -1.6), V2(-0.42, -1.9), V2(-0.5, -2.9)]);
    const hg = new THREE.ExtrudeGeometry(sh, { depth: 0.5, bevelEnabled: true, bevelThickness: 0.12, bevelSize: 0.08, bevelSegments: 3, curveSegments: 5 }), head = new THREE.Mesh(hg, mat(0xf2cfae, { roughness: 0.8 })); head.position.z = -1.5; head.receiveShadow = true; s.scene.add(head);
    const eye = add(s, new THREE.SphereGeometry(0.2, 24, 18), 0xffffff, [-1.42, 0.3, -0.92]); eye.scale.set(0.75, 0.95, 0.5); add(s, new THREE.SphereGeometry(0.1, 18, 14), 0x2b2320, [-1.52, 0.3, -0.84]).scale.set(0.8, 1, 0.5);
    // 脳：しわのある半透明のかたまり（中の場所が見えるように）
    const g = new THREE.SphereGeometry(1, 150, 104), p = g.attributes.position, v = new THREE.Vector3();
    for (let i = 0; i < p.count; i++) { v.fromBufferAttribute(p, i); const a = v.x * 8.5 + 2.3 * Math.sin(v.y * 4.3 + 1.2) + 1.5 * Math.sin(v.z * 5.1), b = v.y * 8 + 2.1 * Math.sin(v.x * 4.7 + 0.4) + 1.3 * Math.sin(v.z * 4.4 + 2), q = 0.5 + 0.5 * Math.sin(v.x * 2.1 + v.y * 3.1 + 1), gr = Math.max(Math.pow(1 - Math.abs(Math.sin(a / 2)), 5) * q, Math.pow(1 - Math.abs(Math.sin(b / 2)), 5) * (1 - q)); let k = 1 - 0.1 * gr; const bump = 0.13 * Math.exp(-((v.x + 0.45) ** 2 * 5 + (v.y + 0.75) ** 2 * 6)); k += bump; p.setXYZ(i, v.x * k * 1.72, v.y * k * (v.y < 0 ? 0.82 : 1.1), v.z * k * 0.86); }
    g.computeVertexNormals(); const shell = new THREE.Mesh(g, mat(0xe59a96, { transparent: true, opacity: 0.5, roughness: 0.55 })); shell.position.set(0.38, 0.95, 0); shell.renderOrder = 3; s.scene.add(shell);
    const cb = new THREE.SphereGeometry(0.5, 40, 40), cp = cb.attributes.position; for (let i = 0; i < cp.count; i++) { v.fromBufferAttribute(cp, i); const k = 1 - 0.05 * Math.pow(Math.abs(Math.sin(v.y * 22)), 6); cp.setXYZ(i, v.x * k * 1.2, v.y * k * 0.8, v.z * k); } cb.computeVertexNormals(); add(s, cb, 0xd88a86, [1.45, -0.02, -0.15]);
    add(s, new THREE.CylinderGeometry(0.19, 0.15, 1.1, 20), 0xe2b09f, [0.78, -0.3, -0.2]).rotation.z = 0.12;
    // 3つの場所
    const spot = (pos, c, r = 0.36) => { const m = mat(c, { emissive: c, emissiveIntensity: 0, roughness: 0.4 }), o = add(s, new THREE.SphereGeometry(r, 30, 22), m, pos); o.scale.set(1.12, 0.8, 0.8); o.castShadow = false; const hm = new THREE.MeshBasicMaterial({ color: c, transparent: true, opacity: 0, depthWrite: false, depthTest: false }), h = new THREE.Mesh(new THREE.SphereGeometry(r * 1.55, 26, 18), hm); h.position.copy(o.position); h.scale.copy(o.scale); h.renderOrder = 6; s.scene.add(h); return { m, hm, o, k: 0, c: new THREE.Color(c) }; };
    const see = spot([1.72, 0.98, 0.35], 0xf0a63a), let_ = spot([0.12, 0.42, 0.42], 0x3f7fd0), col = spot([0.92, 0.36, 0.38], 0x35a95c), off = new THREE.Color(0xb98f8c);
    // 信号の粒（脳の手前に重ねて見せる）
    const over = f => { f.mesh.renderOrder = 8; f.mesh.material.transparent = true; f.mesh.material.depthTest = false; return f; };
    const f0 = over(flow(s, [[-3.2, -0.42, 0.1], [-2.3, 0.0, -0.3], [-1.55, 0.3, -0.7]], { n: 8, color: 0xf2a51f, size: 0.055, speed: 0.4, glow: true })), f1 = over(flow(s, [[-1.35, 0.34, -0.6], [-0.4, 0.62, 0.3], [0.7, 0.95, 0.6], [1.7, 1.0, 0.5]], { n: 13, color: 0xffd257, size: 0.06, speed: 0.3, glow: true }));
    const f2 = over(flow(s, [[1.7, 0.95, 0.6], [1.15, 0.86, 0.85], [0.5, 0.72, 0.85], [0.14, 0.46, 0.7]], { n: 8, color: 0xbfe0ff, size: 0.06, speed: 0.42, glow: true })), f3 = over(flow(s, [[0.2, 0.36, 0.75], [0.52, 0.12, 0.85], [0.88, 0.32, 0.75]], { n: 7, color: 0x9dffb0, size: 0.07, speed: 0.6, glow: true }));
    // 見ている紙と「7」
    const card = new THREE.Group(); card.position.set(-3.65, -0.55, 0); card.rotation.y = 0.35; s.scene.add(card); add(s, new THREE.BoxGeometry(1.15, 1.45, 0.07), mat(0xffffff, { emissive: 0xffffff, emissiveIntensity: 0.22 }), [0, 0, 0], card); add(s, seven(0.05), 0x22262b, [0, 0, 0.06], card).scale.setScalar(0.98); add(s, new THREE.BoxGeometry(1.3, 0.12, 0.5), 0xc9a77c, [0, -0.78, 0], card);
    // 心に浮かぶもの（ふきだし）
    const bub = new THREE.Group(); bub.position.set(-3.15, 1.6, 0); s.scene.add(bub); const wm = mat(0xffffff, { roughness: 0.9, emissive: 0xffffff, emissiveIntensity: 0.18 }); for (const q of [[0, 0, 0.72], [-0.62, -0.06, 0.5], [0.62, -0.04, 0.52], [-0.32, 0.3, 0.5], [0.34, 0.32, 0.52]]) { const o = add(s, new THREE.SphereGeometry(q[2], 26, 18), wm, [q[0], q[1], -0.3], bub); o.scale.z = 0.35; o.castShadow = false; }
    const dots = [[-2.02, 1.5, 0.13], [-1.72, 1.38, 0.09]].map(q => { const o = add(s, new THREE.SphereGeometry(q[2], 16, 12), wm, [q[0], q[1], -0.2]); o.castShadow = false; return o; });
    const gm = mat(0x9aa1a8, { roughness: 0.4 }), g7 = add(s, seven(0.2), gm, [0, 0, 0.12], bub); g7.scale.setScalar(1.05); g7.castShadow = false; const grey = new THREE.Color(0x30353b), green = new THREE.Color(0x2fae5b);
    const PN = 26, pm = new THREE.InstancedMesh(new THREE.SphereGeometry(0.05, 10, 8), new THREE.MeshBasicMaterial({ color: 0x49c877 }), PN), M4 = new THREE.Matrix4(); pm.frustumCulled = false; bub.add(pm);
    const L0 = s.label('見る場所', [1.95, 1.42, 0.4]), L1 = s.label('文字の場所', [-0.15, 0.82, 0.5], { acc: true }), L2 = s.label('色の場所', [0.98, -0.42, 0.5], { acc: true }), L3 = s.label('', [-3.15, 2.4, 0]), L4 = s.label('黒い文字', [-3.65, -1.9, 0]);
    let mix = 0, vis = 0;
    return (t, dt) => {
      const k = s.step, e = Math.min(1, dt * 3), up = (o, w) => { o.k += (w - o.k) * e; o.m.color.copy(off).lerp(o.c, 0.25 + 0.75 * o.k); o.m.emissiveIntensity = o.k * (0.75 + 0.25 * Math.sin(t * 5)); o.hm.opacity = o.k * (0.3 + 0.08 * Math.sin(t * 5)); };
      up(see, s.st > 0.7 || k ? (k ? 0.45 : 1) : 0); up(let_, k > 0 && s.st > 0.6 ? 1 : 0); up(col, k === 2 && s.st > 1.1 ? 1 : 0);
      f2.on = k > 0; f3.on = k === 2 && s.st > 0.8; mix += ((k === 2 && s.st > 1.3 ? 1 : 0) - mix) * e; vis += ((k > 0 && s.st > 0.5 ? 1 : 0) - vis) * e;
      bub.scale.setScalar(Math.max(0.001, vis)); dots.forEach(o => o.scale.setScalar(Math.max(0.001, vis))); gm.color.copy(grey).lerp(green, mix); gm.emissive.copy(green); gm.emissiveIntensity = mix * 0.35; g7.rotation.y = 0.25 * Math.sin(t * 1.3);
      for (let i = 0; i < PN; i++) { const u = (i / PN + t * 0.22) % 1, a = i * 2.4, r = 0.35 + u * 0.75, z = mix * Math.sin(u * PI); M4.makeScale(z, z, z); M4.setPosition(r * Math.cos(a), r * 0.62 * Math.sin(a), 0.2); pm.setMatrixAt(i, M4); } pm.instanceMatrix.needsUpdate = true;
      L0.show = true; L1.show = k > 0; L2.show = k > 0; L2.el.classList.toggle('acc', k === 2); L3.show = vis > 0.6; L3.set(k === 2 ? '色が浮かぶ' : '黒い7のまま');
    };
  },
});
