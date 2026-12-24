// 電気の通り道：解説の3D図解。1枚目＝回路はどこが切れても、ぜんぶがいっせいに止まる／2枚目＝金ぞくの中には動ける電気の粒（電子）がたくさんあり、プラスチックにはほとんどない
import { THREE, figure, mat, add, flow, tube } from '../../assets/three/fig3d.js';
import { rbox } from '../../assets/three/kit3d.js';
const PI = Math.PI, clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), lerp = (a, b, k) => a + (b - a) * k, sm = (a, b, x) => { x = clamp((x - a) / (b - a)); return x * x * (3 - 2 * x); };
const rnd = (seed => () => (seed = (seed * 16807) % 2147483647) / 2147483647)(2718);

// ---- 1枚目：わのどこか1か所が切れると ----
figure('fig3d-1', {
  bg: 0x2f3a46, size: 6, fov: 30, hemi: 1.15, sunI: 1.7, swing: 0.12, phMin: 0.1,
  cam: { tgt: [0, 0.35, 0.05], dist: 9.7, th: 0.12, ph: 0.68 }, auto: 6,
  steps: [
    { b: 'つながる', note: '＋きょく→豆電球→－きょくが、1つのわ。電気がぐるっと通って、明かりがつきます。' },
    { b: '左が切れる', note: '－きょくの側が切れました。切れ目の手前まで電気が来ているように思えますが、わのぜんぶで、いっせいに止まります。' },
    { b: '右が切れる', note: '＋きょくの側が切れても同じ。わのどこか1か所が切れるだけで、明かりは消えます。' },
  ],
  build(s) {
    const tb = add(s, new THREE.CylinderGeometry(4.1, 4.25, 0.24, 90), 0x5b6773, [0, -0.12, 0]); tb.castShadow = false; const Z = 1.35, Y = 0.1;
    // かん電池（右が＋）
    const bt = new THREE.Group(); bt.position.set(0, 0.36, Z); bt.rotation.z = -PI / 2; s.scene.add(bt); const cy = (a, b, h, c, y, o) => { const m = add(s, new THREE.CylinderGeometry(a, b, h, 40), mat(c, o), [0, y, 0], bt); return m; };
    cy(0.35, 0.35, 1.05, 0x2f6fa3, -0.22, { roughness: 0.4 }); cy(0.352, 0.352, 0.5, 0xd98f2f, 0.55, { roughness: 0.4 }); const M = { metalness: 0.55, roughness: 0.3 }; cy(0.33, 0.33, 0.06, 0xcfd6db, 0.82, M); cy(0.13, 0.13, 0.13, 0xdfe5e8, 0.9, M); cy(0.33, 0.33, 0.06, 0xcfd6db, -0.77, M);
    // 豆電球とソケット
    const lp = new THREE.Group(); lp.position.set(0, 0, -1.25); s.scene.add(lp); add(s, rbox(1.3, 0.3, 0.8, 0.08), 0xe9e4d8, [0, 0.16, 0], lp); add(s, new THREE.CylinderGeometry(0.27, 0.27, 0.3, 30), mat(0xb9c0c4, M), [0, 0.44, 0], lp); for (let i = 0; i < 3; i++) { const o = add(s, new THREE.TorusGeometry(0.272, 0.022, 8, 40), mat(0x9aa2a7, M), [0, 0.36 + i * 0.09, 0], lp); o.rotation.x = PI / 2 + 0.06; }
    for (const q of [-1, 1]) add(s, new THREE.CylinderGeometry(0.09, 0.09, 0.1, 20), mat(0xc9a24a, M), [q * 0.5, 0.35, 0], lp);
    const gm = mat(0xfff4cf, { transparent: true, opacity: 0.32, roughness: 0.08, emissive: 0xffd25e, emissiveIntensity: 0, depthWrite: false }), gl = new THREE.Mesh(new THREE.SphereGeometry(0.52, 36, 26), gm); gl.position.y = 1.05; gl.renderOrder = 4; lp.add(gl);
    const cl = []; for (let i = 0; i <= 90; i++) { const u = i / 90; cl.push(new THREE.Vector3(lerp(-0.2, 0.2, u), 1.08 + 0.05 * Math.sin(u * PI * 14), 0.05 * Math.cos(u * PI * 14))); } const fm = new THREE.MeshStandardMaterial({ color: 0x8b6b55, emissive: 0xffc23c, emissiveIntensity: 0 }), fil = new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(cl), 180, 0.018, 6), fm); lp.add(fil); for (const q of [-1, 1]) add(s, new THREE.CylinderGeometry(0.014, 0.014, 0.56, 8), mat(0xcfd6db, M), [q * 0.2, 0.82, 0], lp);
    const gc = document.createElement('canvas'); gc.width = gc.height = 256; const g2 = gc.getContext('2d'), gd = g2.createRadialGradient(128, 128, 6, 128, 128, 126); gd.addColorStop(0, 'rgba(255,226,140,.95)'); gd.addColorStop(0.3, 'rgba(255,206,96,.42)'); gd.addColorStop(1, 'rgba(255,190,70,0)'); g2.fillStyle = gd; g2.fillRect(0, 0, 256, 256); const halo = new THREE.Sprite(new THREE.SpriteMaterial({ map: new THREE.CanvasTexture(gc), transparent: true, opacity: 0, depthWrite: false, depthTest: false, blending: THREE.AdditiveBlending })); halo.position.set(0, 1.08, -1.25); halo.scale.setScalar(4.6); halo.renderOrder = 5; s.scene.add(halo);
    // どう線：電池→切れ目の場所→ソケット（左右それぞれ）。まん中の1本が外れる
    const cu = mat(0xc87b43, { metalness: 0.4, roughness: 0.4 }), side = [-1, 1].map(q => { const c = q > 0 ? 0xd2473a : 0x20262d, V = a => a.map(p => [p[0] * q, p[1], p[2]]); tube(s, V([[1.0, 0.36, Z], [1.35, 0.3, Z + 0.02], [1.9, Y, Z], [2.55, Y, Z - 0.25], [2.85, Y, 0.52]]), { r: 0.062, color: c }); tube(s, V([[2.85, Y, -0.42], [2.62, Y, -1.05], [1.9, Y, -1.4], [1.1, 0.2, -1.3], [0.52, 0.42, -1.25]]), { r: 0.062, color: c });
      for (const z of [0.52, -0.42]) add(s, new THREE.SphereGeometry(0.075, 16, 12), cu, [2.85 * q, Y, z]); const pc = new THREE.Group(); s.scene.add(pc); const w = add(s, new THREE.CylinderGeometry(0.062, 0.062, 0.84, 16), c, [0, 0, 0], pc); w.rotation.x = PI / 2; for (const z of [-0.45, 0.45]) add(s, new THREE.SphereGeometry(0.075, 16, 12), cu, [0, 0, z], pc); return { pc, q, k: 0 }; });
    // 電気が通っている印（黄色い粒・シミュと同じ表し方。＋きょく→－きょく）
    const path = [[1.0, 0.36, Z], [1.35, 0.3, Z + 0.02], [1.9, Y, Z], [2.55, Y, Z - 0.25], [2.85, Y, 0.52], [2.85, Y, 0], [2.85, Y, -0.42], [2.62, Y, -1.05], [1.9, Y, -1.4], [1.1, 0.2, -1.3], [0.52, 0.42, -1.25]], all = path.concat([[0.24, 0.62, -1.25], [0.2, 1.05, -1.25], [0, 1.1, -1.25], [-0.2, 1.05, -1.25], [-0.24, 0.62, -1.25]], path.map(p => [-p[0], p[1], p[2]]).reverse(), [[-0.5, 0.36, Z], [0, 0.36, Z], [0.5, 0.36, Z]]);
    const fl = flow(s, all, { n: 56, color: 0xffd23f, size: 0.092, speed: 0.075, glow: true, closed: true }); fl.mesh.renderOrder = 3; let on = 1; const S0 = s.label('＋きょく', [1.02, 0.86, Z]), S1 = s.label('－きょく', [-1.02, 0.86, Z]), S2 = s.label('豆電球', [0, 1.75, -1.25]), S3 = s.label('ここが切れた', [-2.7, 1.25, 0], { acc: true }), S4 = s.label('', [0, 0, 2.55], { dk: true, pri: 2 });
    return (t, dt) => {
      const k = s.step, e = Math.min(1, dt * 5); side.forEach(o => { const w = (o.q < 0 && k === 1) || (o.q > 0 && k === 2) ? 1 : 0; o.k += (w - o.k) * e; o.pc.position.set(2.85 * o.q + 0.14 * o.q * o.k, Y + 0.72 * o.k, 0.05); o.pc.rotation.set(0.45 * o.k, 0.3 * o.q * o.k, 0); });
      const c = side[0].k < 0.06 && side[1].k < 0.06; on = clamp(on + (c ? dt * 4 : -dt * 9)); fl.on = on > 0.02; fl.speed = 0.075 * on; fl.k = 1; gm.emissiveIntensity = on * 0.5; gm.opacity = 0.3 + 0.25 * on; fm.emissiveIntensity = on * 3; halo.material.opacity = on * (0.8 + 0.04 * Math.sin(t * 9));
      S3.show = k > 0; S3.at(k === 1 ? -2.75 : 2.75, 1.3, 0); S4.set(on > 0.5 ? '電気が ぐるっと通る' : 'どこにも通らない');
    };
  },
});

// ---- 2枚目：金ぞくの中とプラスチックの中 ----
figure('fig3d-2', {
  bg: 0xe8edf0, size: 6, fov: 30, hemi: 1.7, sunI: 2.1, swing: 0.12, phMin: -0.1,
  cam: { tgt: [0, 0, 0], dist: 9.8, th: -0.2, ph: 0.24 }, auto: 7,
  steps: [
    { b: '金ぞくの中', note: '金ぞくの中を大きくした所。つぶ（どうの原子）のすき間を、小さな電気の粒（電子）があちこちへ動いています。' },
    { b: 'つなぐと', note: 'かん電池につないでわにすると、電気の粒がいっせいに同じ向きへ動き出します。これが「電気が通る」ことです。' },
    { b: 'プラスチック', note: 'プラスチックの中の電気の粒は、原子からはなれて動くことがほとんどできません。だから電気を通しません。' },
  ],
  build(s) {
    const LX = 5.3, NX = 8, NY = 3, NZ = 3, p = 0.74, atoms = []; for (let i = 0; i < NX; i++) for (let j = 0; j < NY; j++) for (let k = 0; k < NZ; k++) atoms.push([(i - (NX - 1) / 2) * p, (j - (NY - 1) / 2) * p, (k - (NZ - 1) / 2) * p, rnd() * 6.28]);
    const am = mat(0xd08a55, { roughness: 0.32, metalness: 0.25 }), im = new THREE.InstancedMesh(new THREE.SphereGeometry(0.25, 26, 18), am, atoms.length), M4 = new THREE.Matrix4(); im.castShadow = im.receiveShadow = true; im.frustumCulled = false; s.scene.add(im);
    const cm = mat(0xe0a070, { transparent: true, opacity: 0.16, depthWrite: false, roughness: 0.2, side: THREE.DoubleSide }), g = new THREE.CylinderGeometry(1.5, 1.5, 6.3, 60, 1, true); g.rotateZ(PI / 2); const cy = new THREE.Mesh(g, cm); cy.renderOrder = 5; s.scene.add(cy); const rm = mat(0xc87b43, { roughness: 0.4 }), rings = [-1, 1].map(q => { const o = new THREE.Mesh(new THREE.TorusGeometry(1.5, 0.05, 12, 70), rm); o.rotation.y = PI / 2; o.position.x = q * 3.15; s.scene.add(o); return o; });
    // 両はし：電池の＋と－
    const pole = [-1, 1].map(q => { const G = new THREE.Group(); G.position.x = q * 3.5; s.scene.add(G); const c = q > 0 ? 0xd2473a : 0x2f5f9d, d = add(s, new THREE.CylinderGeometry(0.62, 0.62, 0.22, 44), mat(0xf7f8f8), [0, 0, 0], G); d.rotation.z = PI / 2; const f = add(s, new THREE.CylinderGeometry(0.66, 0.66, 0.16, 44), c, [0, 0, 0], G); f.rotation.z = PI / 2; const a = new THREE.BoxGeometry(0.06, 0.16, 0.62), b = new THREE.BoxGeometry(0.06, 0.62, 0.16); add(s, a, 0xffffff, [q * -0.13, 0, 0], G); if (q > 0) add(s, b, 0xffffff, [q * -0.13, 0, 0], G); return G; });
    const N = 64, em = mat(0x2456d6, { roughness: 0.25, emissive: 0x2f6bff, emissiveIntensity: 0.55 }), el = new THREE.InstancedMesh(new THREE.SphereGeometry(0.092, 16, 12), em, N); el.frustumCulled = false; s.scene.add(el);
    const E = Array.from({ length: N }, (_, i) => { const a = atoms[Math.floor(i / N * atoms.length)]; const sl = [-1.5, -0.5, 0.5, 1.5]; return { x: (rnd() - 0.5) * LX, y: sl[Math.floor(rnd() * 4)] * p * 0.86, z: sl[Math.floor(rnd() * 4)] * p * 0.86, f: [1.6 + rnd() * 1.7, 1.4 + rnd() * 1.6, 1.5 + rnd() * 1.5], h: [rnd() * 6.28, rnd() * 6.28, rnd() * 6.28], a, u: rnd() * 6.28, w: 2.2 + rnd() * 1.4 }; });
    const AR = [-1.9, 0, 1.9].map(x => { const G = new THREE.Group(), m = new THREE.MeshStandardMaterial({ color: 0x2456d6, roughness: 0.5 }), a = new THREE.Mesh(new THREE.CylinderGeometry(0.06, 0.06, 0.9, 14), m), b = new THREE.Mesh(new THREE.ConeGeometry(0.17, 0.36, 20), m); a.rotation.z = b.rotation.z = -PI / 2; b.position.x = 0.6; G.add(a, b); G.position.set(x, 1.78, 0); s.scene.add(G); return G; });
    const L0 = s.label('どうの原子', [-2.0, 1.2, 0.8]), L1 = s.label('電気の粒（電子）', [0.4, -1.72, 1.0], { acc: true }), L2 = s.label('－きょく', [-3.5, -1.95, 0]), L3 = s.label('＋きょく', [3.5, -1.95, 0]); const cA = new THREE.Color(0xd08a55), cB = new THREE.Color(0x9ccbb6), cC = new THREE.Color(0xe0a070), cD = new THREE.Color(0xbfe3d4); let pl = 0, con = 0, drift = 0;
    return (t, dt) => {
      const k = s.step, e = Math.min(1, dt * 4); pl += ((k === 2 ? 1 : 0) - pl) * e; con += ((k > 0 ? 1 : 0) - con) * e; const go = k === 1 ? sm(0.7, 1.5, s.st) : 0; drift += dt * go * 1.05; am.color.copy(cA).lerp(cB, pl); am.metalness = 0.25 * (1 - pl); cm.color.copy(cC).lerp(cD, pl); rm.color.setHex(0xc87b43).lerp(cB, pl);
      atoms.forEach((a, i) => { const q = 0.02 * Math.sin(t * 9 + a[3]); M4.makeTranslation(a[0] + q, a[1] + 0.02 * Math.sin(t * 8 + a[3] * 2), a[2]); im.setMatrixAt(i, M4); }); im.instanceMatrix.needsUpdate = true;
      E.forEach((o, i) => { const w = 0.3 * (1 - 0.45 * go); let x = o.x + drift; x = ((x + LX / 2) % LX + LX) % LX - LX / 2; const fx = x + w * Math.sin(t * o.f[0] + o.h[0]) * (1 - pl), fy = o.y + 0.16 * Math.sin(t * o.f[1] + o.h[1]), fz = o.z + 0.16 * Math.sin(t * o.f[2] + o.h[2]), a = o.a, b = t * o.w + o.u, bx = a[0] + 0.34 * Math.cos(b), by = a[1] + 0.34 * Math.sin(b) * Math.cos(o.h[0]), bz = a[2] + 0.34 * Math.sin(b) * Math.sin(o.h[0]), z = lerp(clamp(Math.min(x + LX / 2, LX / 2 - x) * 4), 1, pl); M4.makeScale(z, z, z); M4.setPosition(lerp(fx, bx, pl), lerp(fy, by, pl), lerp(fz, bz, pl)); el.setMatrixAt(i, M4); }); el.instanceMatrix.needsUpdate = true;
      pole.forEach((G, i) => { G.visible = con > 0.02; G.position.x = (i ? 1 : -1) * (3.5 + (1 - con) * 1.4); G.scale.setScalar(Math.max(0.001, con)); }); AR.forEach((G, i) => { G.visible = go > 0.02; G.scale.setScalar(Math.max(0.001, go)); G.position.x = [-1.9, 0, 1.9][i] + 0.12 * Math.sin(t * 3); }); L2.show = L3.show = con > 0.7; L0.set(k === 2 ? 'プラスチックの原子' : 'どうの原子'); L1.set(k === 2 ? 'はなれられない' : k === 1 && go > 0.5 ? 'いっせいに動く' : '電気の粒（電子）');
    };
  },
});
