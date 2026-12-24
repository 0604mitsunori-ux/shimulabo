// 脈拍：解説の3D図解。心臓が縮むと、血管のかべのふくらみが波になって手首へ伝わる
import { THREE, figure, mat, add, flow } from '../../assets/three/fig3d.js';
const PI = Math.PI, V = (x, y, z) => new THREE.Vector3(x, y, z), lerp = (a, b, k) => a + (b - a) * k, clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), sm = (a, b, x) => { x = clamp((x - a) / (b - a)); return x * x * (3 - 2 * x); };
figure('fig3d-1', {
  bg: 0xf6ece6, size: 5, fov: 30, hemi: 1.75, sunI: 2.1, swing: 0.08, phMin: -0.2,
  cam: { tgt: [-0.1, 0.55, 0], dist: 10.6, th: 0.1, ph: 0.14 }, auto: 7,
  steps: [
    { b: '①心臓', note: '心臓がギュッと縮むたびに、血液が太い血管へ押し出され、血管のかべがふくらみます。', cam: { tgt: [-2.1, 0.75, 0], dist: 6.2, th: 0.1, ph: 0.1 } },
    { b: '②波が進む', note: 'ふくらみは波のように、血管のかべを伝わって手首まで進みます（ゆっくり再生）。血液そのものより、波のほうがずっと速く進みます。', cam: { tgt: [-0.1, 0.55, 0], dist: 10.6, th: 0.1, ph: 0.14 }, sec: 9 },
    { b: '③手首', note: '手首の親指側は、血管が皮ふのすぐ下を通る所。指を当てると、とどいた波が「トン、トン」と感じられます。これが脈拍です。', cam: { tgt: [2.05, 1.05, 0], dist: 6, th: 0.2, ph: 0.24 }, sec: 9 },
  ],
  ctl: [{ id: 'b', label: '1分間の脈拍', min: 40, max: 140, step: 4, val: 72, fmt: v => v + '回（15秒で' + v / 4 + '回）' }],
  build(s) {
    const skin = mat(0xf0bf98, { transparent: true, opacity: 0.3, depthWrite: false, roughness: 0.6 }), sk2 = mat(0xf2c09b, { roughness: 0.55 }), B = new THREE.Group(); s.scene.add(B); const X0 = -2.45;
    const part = (g, p, r = [0, 0, 0], q = [1, 1, 1], m = skin) => { const o = new THREE.Mesh(g, m); o.position.set(...p); o.rotation.set(...r); o.scale.set(...q); o.renderOrder = m === skin ? 6 : 0; o.castShadow = m !== skin; B.add(o); return o; };
    const pr = new THREE.SplineCurve([[0.86, -1.9], [0.9, -1], [0.98, -0.2], [1.12, 0.6], [1.1, 1.0], [0.86, 1.28], [0.44, 1.46], [0.24, 1.6], [0.22, 1.82]].map(q => new THREE.Vector2(...q))).getPoints(44);
    part(new THREE.LatheGeometry(pr, 44), [X0, 0, 0], [0, 0, 0], [1, 1, 0.58]); part(new THREE.SphereGeometry(0.5, 34, 26), [X0, 2.2, 0], [0, 0, 0], [0.9, 1.12, 0.95]);
    part(new THREE.CapsuleGeometry(0.24, 1.6, 8, 20), [X0 - 1.18, -0.1, 0], [0, 0, -0.1]);
    // 横へのばした腕（手のひらは手前・親指は上）
    const arm = new THREE.CatmullRomCurve3([V(X0 + 0.75, 0.98, 0), V(-0.9, 0.9, 0), V(0.4, 0.78, 0), V(1.6, 0.7, 0), V(2.35, 0.68, 0)]), ag = new THREE.TubeGeometry(arm, 70, 1, 24, false), ap = ag.attributes.position, rr = [0.34, 0.33, 0.29, 0.3, 0.28, 0.22, 0.19]; for (let i = 0; i <= 70; i++) { const c = arm.getPointAt(i / 70), f = i / 70 * 6, a = Math.min(5, Math.floor(f)), r = lerp(rr[a], rr[a + 1], f - a); for (let j = 0; j <= 24; j++) { const n = i * 25 + j; ap.setXYZ(n, c.x + (ap.getX(n) - c.x) * r, c.y + (ap.getY(n) - c.y) * r, c.z + (ap.getZ(n) - c.z) * r * 0.86); } } ag.computeVertexNormals(); part(ag, [0, 0, 0]);
    part(new THREE.CapsuleGeometry(0.27, 0.34, 10, 22), [2.68, 0.66, 0], [0, 0, PI / 2], [1.08, 1, 0.52]); [[0.24, 0.5], [0.08, 0.56], [-0.08, 0.52], [-0.23, 0.42]].forEach(([y, l]) => part(new THREE.CapsuleGeometry(0.078, l, 6, 14), [2.98 + l / 2, 0.66 + y, 0], [0, 0, PI / 2])); part(new THREE.CapsuleGeometry(0.09, 0.36, 6, 14), [2.62, 1.1, 0.04], [0, 0, -0.5]);
    // 血管：心臓→うで→手首の親指側
    const curve = new THREE.CatmullRomCurve3([[X0 + 0.06, 0.62, 0.12], [X0 + 0.02, 0.98, 0.14], [X0 + 0.24, 1.18, 0.12], [X0 + 0.62, 1.12, 0.1], [X0 + 1.1, 0.98, 0.1], [-0.6, 0.86, 0.1], [0.5, 0.78, 0.12], [1.4, 0.8, 0.14], [2.1, 0.84, 0.15], [2.4, 0.82, 0.14], [2.75, 0.7, 0.12]].map(p => V(...p)));
    const SG = 220, RS = 14, tg = new THREE.TubeGeometry(curve, SG, 1, RS, false), p0 = tg.attributes.position.array.slice(), C = Array.from({ length: SG + 1 }, (_, i) => curve.getPointAt(i / SG)); tg.setAttribute('color', new THREE.BufferAttribute(new Float32Array(p0.length), 3));
    const tube = new THREE.Mesh(tg, new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.4 })); tube.frustumCulled = false; tube.castShadow = true; B.add(tube); const cA = new THREE.Color(0xc9444c), cB = new THREE.Color(0xffc21f), cc = new THREE.Color();
    // 心臓（先は向かって右下）
    const hg = new THREE.LatheGeometry(new THREE.SplineCurve([[0.001, -0.62], [0.2, -0.46], [0.38, -0.12], [0.42, 0.16], [0.3, 0.36], [0.001, 0.42]].map(q => new THREE.Vector2(...q))).getPoints(30), 40), he = part(hg, [X0 + 0.22, 0.42, 0.12], [0, 0, 0.55], [1, 1, 0.86], mat(0xc13c46, { roughness: 0.35 }));
    // 手首に当てる3本の指（人さし指・中指・薬指）
    const H = new THREE.Group(); s.scene.add(H); [[1.68, 0.02], [1.96, 0], [2.24, 0.02]].forEach(([x, y]) => { const o = new THREE.Mesh(new THREE.CapsuleGeometry(0.115, 0.9, 8, 18), sk2); o.position.set(x, 1.58 + y, 0.36); o.rotation.x = 0.42; o.castShadow = true; H.add(o); const n = new THREE.Mesh(new THREE.SphereGeometry(0.085, 18, 12), mat(0xf7d9c8, { roughness: 0.3 })); n.scale.set(0.85, 1.25, 0.4); n.position.set(x, 1.2 + y, 0.3); H.add(n); }); const hp = (g, p, r, q = [1, 1, 1]) => { const o = new THREE.Mesh(g, sk2); o.position.set(...p); o.rotation.set(...r); o.scale.set(...q); o.castShadow = true; H.add(o); }; hp(new THREE.SphereGeometry(0.5, 32, 24), [2.02, 2.36, 0.76], [0.42, 0, -0.06], [0.98, 1.22, 0.46]); hp(new THREE.CapsuleGeometry(0.1, 0.42, 8, 18), [2.5, 1.86, 0.5], [0.42, 0, 0.1]); hp(new THREE.CapsuleGeometry(0.12, 0.5, 8, 18), [1.46, 2.12, 0.55], [0.3, 0, -0.32]); hp(new THREE.CapsuleGeometry(0.27, 2.2, 10, 24), [2.24, 4.0, 1.3], [0.34, 0, -0.12]);
    const ring = new THREE.Mesh(new THREE.TorusGeometry(0.2, 0.025, 8, 40), new THREE.MeshBasicMaterial({ color: 0xe06a2c, transparent: true })); ring.position.set(1.96, 0.88, 0.42); s.scene.add(ring);
    const L0 = s.label('心臓', [X0 + 0.25, -0.62, 0.3]), L1 = s.label('血管（動脈）', [-0.3, 1.25, 0.2]), L2 = s.label('ふくらみの波', [0, 0, 0], { acc: true, pri: 2 }), L3 = s.label('親指側', [2.95, 1.35, 0.1]), L4 = s.label('トン', [1.4, 1.22, 0.4], { acc: true, pri: 2 }), L5 = s.label('手首', [2.05, 0.3, 0.2]);
    let ph = 0; s.onStep = () => { ph = 0; }; s.onCtl = () => { if (s.step === 1) s.setStep(2, true); };
    return (t, dt) => {
      const k = s.step, slow = k === 1, per = slow ? 3 : 60 / s.v.b, tr = slow ? 2.1 : Math.min(0.34, per * 0.6), W = slow ? 0.035 : 0.05; ph += dt; if (ph > per) ph -= per; const beat = d => { const q = clamp(1 - Math.abs(ph - d) / (slow ? 0.3 : Math.min(0.13, per * 0.22))); return q * q * (3 - 2 * q); };
      const uf = (ph - (slow ? 0.35 : 0.08)) / tr, pos = tg.attributes.position.array, col = tg.attributes.color.array;
      for (let i = 0; i <= SG; i++) { const u = i / SG, d = u - uf, g = uf < -0.15 ? 0 : Math.exp(-((d / (d > 0 ? W : W * 1.9)) ** 2)), r = lerp(0.085, 0.048, Math.pow(u, 0.6)) * (1 + 1.25 * g), c = C[i]; cc.copy(cA).lerp(cB, g * 0.95); for (let j = 0; j <= RS; j++) { const n = (i * (RS + 1) + j) * 3; pos[n] = c.x + (p0[n] - c.x) * r; pos[n + 1] = c.y + (p0[n + 1] - c.y) * r; pos[n + 2] = c.z + (p0[n + 2] - c.z) * r; col[n] = cc.r; col[n + 1] = cc.g; col[n + 2] = cc.b; } }
      tg.attributes.position.needsUpdate = tg.attributes.color.needsUpdate = true; tg.computeVertexNormals();
      const b = beat(slow ? 0.3 : 0.08), z = 1 - 0.17 * b; he.scale.set(z, 1 - 0.1 * b, 0.86 * z);
      const uw = 0.87, hit = beat((slow ? 0.35 : 0.08) + tr * uw); H.position.y = -0.15 + 0.06 * hit; H.visible = k > 0; ring.visible = hit > 0.05 && k > 0; ring.scale.setScalar(1 + 0.9 * hit); ring.material.opacity = hit;
      L0.show = k < 2; L1.show = k === 1 && (uf < 0.15 || uf > 0.75); L2.show = k === 1 && uf > 0.12 && uf < 0.8; if (L2.show) { const c = C[Math.round(clamp(uf) * SG)]; L2.at(c.x, c.y + 0.3, c.z); } L3.show = k === 2; L4.show = k > 0 && hit > 0.25; L5.show = k > 0; L5.at(2.05, k === 1 ? 0 : 0.3, 0.2);
    };
  },
});
