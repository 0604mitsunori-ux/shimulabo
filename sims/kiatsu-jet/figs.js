// 気圧：解説の3D図解（①高気圧は空気が下り、低気圧は空気が上がる ②海面更正気圧＝海面の高さにそろえた気圧）
import { THREE, figure, mat, add } from '../../assets/three/fig3d.js';
import { arrow } from '../../assets/three/anim3d.js';
import { tree, building, house, sunBall } from '../../assets/three/kit3d.js';
const cl = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x)), mix = (a, b, k) => a + (b - a) * k, sm = x => { x = cl(x); return x * x * (3 - 2 * x); };
let seed = 91; const rnd = () => (seed = seed * 16807 % 2147483647) / 2147483647;
const XZ = (r, a) => [r * Math.cos(a), -r * Math.sin(a)];       // a がふえる向き＝上から見て反時計回り
const inst = (s, geo, m, n, sh = true) => { const o = new THREE.InstancedMesh(geo, m, n); o.castShadow = sh; o.frustumCulled = false; s.scene.add(o); return o; };
const town = (s, x, y, z, k = 1) => { const g = new THREE.Group(); g.position.set(x, y, z); g.scale.setScalar(k); for (const [a, b, f, c] of [[-0.55, -0.35, 5, 0xb9c6cf], [0.1, -0.55, 8, 0xcbb9a6], [0.7, -0.3, 4, 0xa9bccb]]) { const q = building({ floors: f, color: c, w: 0.9, d: 0.8, fh: 0.2 }); q.scale.setScalar(0.62); q.position.set(a, 0, b); g.add(q); } for (const [a, b, c] of [[-0.65, 0.45, 0xb65b45], [0.75, 0.5, 0x4f7f96]]) { const q = house({ roof: c }); q.scale.setScalar(0.24); q.position.set(a, 0, b); g.add(q); } for (const [a, b] of [[-1.15, 0.1], [1.2, 0.1], [0.05, 0.75]]) { const q = tree({ h: 0.5 }); q.position.set(a, 0, b); g.add(q); } s.scene.add(g); return g; };

figure('fig3d-1', {
  bg: 0xa9d2ec, size: 6, fov: 30, hemi: 1.6, swing: 0.07, phMin: 0.05, cam: { tgt: [0, 1.5, 0], dist: 11.4, th: 0.1, ph: 0.27 }, auto: 8,
  steps: [
    { b: '高気圧', note: '高気圧の真ん中では、上の空気がゆっくり下りてきます。空気が下りる所は雲ができにくく、晴れやすくなります。' },
    { b: '低気圧', note: '低気圧の真ん中では、まわりから集まった空気が上がっていきます。空気が上がる所は雲ができやすく、雨がふりやすくなります。' },
    { b: '町を通ると', note: '高気圧がはなれて低気圧が近づくと、町の気圧は下がっていきます。このページの数字は、この変化の大きさです。', sec: 11 },
  ],
  build(s) {
    const GR = 4.5; add(s, new THREE.CylinderGeometry(GR, GR * 0.97, 0.4, 80), [mat(0x9c7a55), mat(0x8cb974), mat(0x9c7a55)], [0, -0.2, 0]).castShadow = false; town(s, 0, 0, 0.1, 0.92); for (let i = 0; i < 9; i++) { const a = i * 0.7 + 0.3, q = tree({ h: 0.42 + rnd() * 0.25 }); q.position.set(Math.cos(a) * (3.3 + rnd() * 0.7), 0, Math.sin(a) * (3.1 + rnd() * 0.7)); s.scene.add(q); }
    const sun = sunBall({ r: 0.34 }); sun.position.set(1.7, 3.35, -2.2); s.scene.add(sun);
    // 雲（低気圧の上）
    const CN = 150, cm = mat(0xffffff, { roughness: 1 }), cloud = inst(s, new THREE.IcosahedronGeometry(1, 2), cm, CN), cs = Array.from({ length: CN }, () => { const a = rnd() * 6.283, r = Math.sqrt(rnd()) * 2.05; return [...XZ(r, a), 2.9 + (rnd() - 0.4) * 0.5 * (1.3 - r / 2.2), 0.26 + rnd() * 0.26]; }), K = new THREE.Color(); cs.forEach((c, i) => cloud.setColorAt(i, K.setScalar(c[2] < 2.85 ? 0.7 + rnd() * 0.08 : 0.9 + rnd() * 0.1)));
    const RN = 90, rain = inst(s, new THREE.CylinderGeometry(0.012, 0.012, 0.24, 5), new THREE.MeshBasicMaterial({ color: 0x3e7fb8 }), RN, false), rs = Array.from({ length: RN }, () => { const a = rnd() * 6.283, r = Math.sqrt(rnd()) * 1.6; return [...XZ(r, a), rnd()]; });
    // 空気の流れ（矢じり）。高＝下りて、時計回りに広がる　低＝反時計回りに集まって、上がる（北半球）
    const pH = (u, a0, o) => { if (u < 0.45) { const k = u / 0.45, r = 0.35 + 0.35 * k * k, p = XZ(r + (a0 % 0.5), a0 - k * 0.6); return o.set(p[0], mix(3.1, 0.22, Math.pow(k, 0.9)), p[1]); } const k = (u - 0.45) / 0.55, r = mix(0.7 + (a0 % 0.5), 2.75, k), p = XZ(r, a0 - 0.6 - 1.5 * k); return o.set(p[0], 0.2, p[1]); };
    const pL = (u, a0, o) => { if (u < 0.55) { const k = u / 0.55, r = mix(2.75, 0.7 + (a0 % 0.4), k), p = XZ(r, a0 + 1.5 * k); return o.set(p[0], 0.2, p[1]); } const k = (u - 0.55) / 0.45, p = XZ(mix(0.7 + (a0 % 0.4), 0.45 + (a0 % 0.4), k), a0 + 1.5 + k * 0.8); return o.set(p[0], mix(0.2, 2.8, Math.pow(k, 1.1)), p[1]); };
    const AN = 74, aH = inst(s, new THREE.ConeGeometry(0.095, 0.34, 10), mat(0x1f6fd0, { emissive: 0x0a2f66, emissiveIntensity: 0.35 }), AN), aL = inst(s, new THREE.ConeGeometry(0.095, 0.34, 10), mat(0xe5562c, { emissive: 0x6b1c08, emissiveIntensity: 0.35 }), AN), as = Array.from({ length: AN }, (_, i) => [i / AN, i * 2.39996]);
    // 気圧計（針）
    const dial = new THREE.Group(); dial.position.set(-2.1, 0.86, 2.5); s.scene.add(dial); const face = add(s, new THREE.CylinderGeometry(0.62, 0.62, 0.1, 48), 0xfdfcf8, [0, 0, 0], dial); face.rotation.x = Math.PI / 2; const rim = add(s, new THREE.TorusGeometry(0.63, 0.07, 12, 48), mat(0xb98a3e, { metalness: 0.4, roughness: 0.35 }), [0, 0, 0.02], dial); rim.castShadow = true; add(s, new THREE.CylinderGeometry(0.05, 0.05, 0.4, 10), 0x7a6a58, [0, -0.78, 0], dial); for (let i = 0; i <= 8; i++) { const a = mix(-2.1, 2.1, i / 8), q = add(s, new THREE.BoxGeometry(0.03, i % 4 ? 0.08 : 0.15, 0.02), i < 4 ? 0xe5562c : i > 4 ? 0x1f6fd0 : 0x59636b, [Math.sin(a) * 0.48, Math.cos(a) * 0.48, 0.07], dial); q.rotation.z = -a; q.castShadow = false; } const nd = new THREE.Group(); nd.position.z = 0.1; dial.add(nd); add(s, new THREE.BoxGeometry(0.045, 0.46, 0.03), 0x22262b, [0, 0.19, 0], nd); add(s, new THREE.CylinderGeometry(0.06, 0.06, 0.05, 16), 0x22262b, [0, 0, 0], nd).rotation.x = Math.PI / 2;
    const bD = arrow(0x1f6fd0, 0.13), bU = arrow(0xe5562c, 0.13); s.scene.add(bD, bU);
    const l1 = s.label('下りる空気', [1.35, 2.15, 0], { acc: true }), l2 = s.label('上がる空気', [1.55, 1.6, 0.3], { acc: true }), l3 = s.label('雲ができる', [0.3, 3.42, 0.4]), l4 = s.label('晴れ', [1.7, 3.75, -2.2]), l5 = s.label('町の気圧', [-2.1, 1.65, 2.5]), l6 = s.label('高気圧', [0, 3.1, 0], { dk: true, pri: 1 }), l7 = s.label('低気圧', [0, 3.1, 0], { dk: true, pri: 1 });
    const M = new THREE.Matrix4(), Q = new THREE.Quaternion(), A = new THREE.Vector3(), B = new THREE.Vector3(), V = new THREE.Vector3(), Y = new THREE.Vector3(0, 1, 0), GAP = 6.7, b0 = new THREE.Color(0x9fd3f5), b1 = new THREE.Color(0xb3bec7); s.scene.background = new THREE.Color(0xa9d2ec); let off = 0;
    const edge = (x, z) => sm((GR - 0.15 - Math.hypot(x, z)) / 0.5);
    return (t, dt) => {
      const k = s.step, T = s.st % 11, want = k === 0 ? 0 : k === 1 ? GAP : GAP * sm((T - 0.8) / 7); off += (want - off) * (dt ? Math.min(1, dt * (k === 2 ? 5 : 2.2)) : 1); const w = off / GAP;
      aH.visible = off < GAP * 0.98; aL.visible = off > GAP * 0.02;
      for (const [im, p, x0, sp] of [[aH, pH, off, 0.1], [aL, pL, off - GAP, 0.11]]) { if (!im.visible) continue; for (let i = 0; i < AN; i++) { const u = (as[i][0] + t * sp) % 1; p(u, as[i][1], A); p(Math.min(0.9999, u + 0.006), as[i][1], B); B.sub(A).normalize(); Q.setFromUnitVectors(Y, B); const z = Math.min(1, Math.min(u, 1 - u) * 16) * edge(A.x + x0, A.z) + 1e-4; M.compose(V.set(A.x + x0, A.y, A.z), Q, B.set(z, z, z)); im.setMatrixAt(i, M); } im.instanceMatrix.needsUpdate = true; }
      cs.forEach((c, i) => { const x = c[0] + off - GAP, z = c[3] * edge(x, c[1]) + 1e-4; M.makeScale(z, z * 0.8, z); M.setPosition(x + Math.sin(t * 0.4 + i) * 0.03, c[2], c[1]); cloud.setMatrixAt(i, M); }); cloud.instanceMatrix.needsUpdate = true;
      rs.forEach((c, i) => { const x = c[0] + off - GAP, u = (c[2] + t * 1.1) % 1, z = edge(x, c[1]) > 0.5 && off > GAP * 0.55 ? 1 : 1e-4; M.makeScale(z, z, z); M.setPosition(x, mix(2.6, 0.12, u), c[1]); rain.setMatrixAt(i, M); }); rain.instanceMatrix.needsUpdate = true;
      s.scene.background.copy(b0).lerp(b1, sm(w)); s.sun.intensity = mix(2.4, 1.35, sm(w)); nd.rotation.z = mix(-1.35, 1.35, sm(w)) + Math.sin(t * 2.3) * 0.02;
      l1.show = k === 0; l2.show = k === 1; l3.show = k === 1 && w > 0.8; l4.show = k === 0 && w < 0.2; l5.show = true; l5.set(k === 0 ? '町の気圧：高い' : k === 1 ? '町の気圧：低い' : w < 0.12 ? '町の気圧：高い' : w > 0.92 ? '町の気圧：低い' : '町の気圧：下がる'); l6.show = k === 2 && off < 3; l7.show = k === 2 && off > GAP - 3; l6.at(off, 3.0, 0); l7.at(off - GAP, 3.45, 0); sun.visible = w < 0.62;
      const q = 0.1 * Math.sin(t * 2.6), xh = off, xl = off - GAP; bD.visible = Math.abs(xh) < 3.4; bD.set([xh, 2.95 + q, 0], [xh, 1.55 + q, 0]); bU.visible = Math.abs(xl) < 3.4; bU.set([xl, 1.15 + q, 0.25], [xl, 2.45 + q, 0.25]);
    };
  },
});

// ② 海面更正気圧：高い町は上の空気が少ない→気圧が低い。海面までの空気の分を足して、くらべられるようにする
figure('fig3d-2', {
  bg: 0xcfe4ef, size: 6, fov: 28, hemi: 1.6, swing: 0.06, phMin: 0.02, cam: { tgt: [0.05, 1.65, 0], dist: 11.6, th: 0.16, ph: 0.16 }, auto: 8,
  steps: [
    { b: '気圧とは', note: '気圧は、上にのっている空気の重さでおされる力です。海ぞいの町の上には、空気がたくさんのっています。' },
    { b: '高い所の町', note: '山の上の町は、のっている空気がその分だけ少ない。だから天気が同じでも、気圧はいつも低くなります。' },
    { b: 'そろえる', note: '山の町の下にも、海面まで空気があると考えて、その分を足します。これが「海面更正気圧」。場所の高さのちがいが消えて、天気による変化をくらべられます。', sec: 10 },
  ],
  build(s) {
    const MX = 1.75, SX = -1.75, HY = 1.55, TOP = 3.75; add(s, new THREE.BoxGeometry(9, 0.6, 3.2), 0x3d8fbf, [0, -0.36, 0]).castShadow = false; add(s, new THREE.BoxGeometry(2.7, 0.66, 2.5), 0x9cba78, [SX, -0.3, 0]).castShadow = false;
    const sh = new THREE.Shape(); sh.moveTo(-1.75, -0.1); sh.bezierCurveTo(-1.25, 0.2, -1.2, HY, -0.8, HY); sh.lineTo(1.0, HY); sh.bezierCurveTo(1.35, HY, 1.5, 0.5, 2.35, -0.1); const mg = new THREE.ExtrudeGeometry(sh, { depth: 2.1, bevelEnabled: true, bevelSize: 0.1, bevelThickness: 0.14, bevelSegments: 4, curveSegments: 20 }); mg.translate(0, -0.1, -1.05); const mm = mat(0x86a968, { transparent: true, roughness: 0.95 }), mt = add(s, mg, mm, [MX, 0, 0]);
    town(s, SX, 0.03, 0.05, 0.62); town(s, MX + 0.05, HY, 0.05, 0.62);
    const R = 0.86, tubeM = c => mat(c, { transparent: true, opacity: 0.2, depthWrite: false, side: THREE.DoubleSide, roughness: 0.2 }), col = (x, y0, y1, c) => { const g = new THREE.Mesh(new THREE.CylinderGeometry(R, R, 1, 48, 1, true), tubeM(c)); g.scale.y = y1 - y0; g.position.set(x, (y0 + y1) / 2, 0.05); s.scene.add(g); const e = new THREE.Mesh(new THREE.TorusGeometry(R, 0.02, 8, 60), new THREE.MeshBasicMaterial({ color: c })); e.rotation.x = Math.PI / 2; e.position.set(x, y1, 0.05); s.scene.add(e); const f = e.clone(); f.position.y = y0 + 0.02; s.scene.add(f); return [g, e, f]; };
    const cA = col(SX, 0.03, TOP, 0x2f7fc4), cB = col(MX + 0.05, HY, TOP, 0x2f7fc4), cC = col(MX + 0.05, 0.03, HY, 0xe07a2c);
    // 空気のつぶ：下ほど多い
    const yOf = u => -1.9 * Math.log(1 - u * (1 - Math.exp(-TOP / 1.9))), N = 330, geo = new THREE.SphereGeometry(0.042, 8, 6), mk = (x, c) => { const m = inst(s, geo, new THREE.MeshBasicMaterial({ color: c }), N, false), P = Array.from({ length: N }, () => { const a = rnd() * 6.283, r = Math.sqrt(rnd()) * (R - 0.08); return [x + r * Math.cos(a), yOf(rnd()), 0.05 + r * Math.sin(a), rnd() * 9]; }); return { m, P }; };
    const pA = mk(SX, 0x2f7fc4), pB = mk(MX + 0.05, 0x2f7fc4), pC = mk(MX + 0.05, 0xe8792a);
    const aA = arrow(0xd6352b, 0.1), aB = arrow(0xd6352b, 0.1), aC = arrow(0xe8792a, 0.1); s.scene.add(aA, aB, aC); const sea = add(s, new THREE.BoxGeometry(8.8, 0.025, 0.025), new THREE.MeshBasicMaterial({ color: 0x1d5f8c }), [0, 0.05, 1.62]); sea.castShadow = false;
    const l1 = s.label('のっている空気', [SX, TOP + 0.02, 0], { acc: true }), l2 = s.label('空気が少ない', [MX, TOP + 0.02, 0], { acc: true }), l3 = s.label('足した空気の分', [MX + 1.75, 0.55, 1.1], { acc: true }), l4 = s.label('海面の高さ', [0, -0.28, 1.65]), l5 = s.label('海ぞいの町', [SX, -0.62, 1.3]), l6 = s.label('山の上の町', [MX + 1.3, HY + 0.42, 0.9]), p1 = s.label('気圧', [SX - 1.18, 1.62, 0.7]), p2 = s.label('気圧：低い', [MX - 1.3, 2.2, 0.75]), M = new THREE.Matrix4(); let c = 0, d = 0;
    return (t, dt) => {
      const k = s.step, e = Math.min(1, dt * 3 + (dt ? 0 : 1)); d += ((k > 0 ? 1 : 0) - d) * e; c += ((k === 2 && s.st > 0.6 ? 1 : 0) - c) * Math.min(1, dt * 2 + (dt ? 0 : 1)); mm.opacity = 1 - 0.72 * c; mt.castShadow = c < 0.5;
      const put = (q, lo, hi, z0) => { q.m.visible = z0 > 0.02; if (!q.m.visible) return; q.P.forEach((p, i) => { const z = p[1] > lo && p[1] < hi ? z0 : 1e-4; M.makeScale(z, z, z); M.setPosition(p[0] + 0.03 * Math.sin(t * 1.6 + p[3]), p[1] + 0.03 * Math.cos(t * 1.3 + p[3] * 2), p[2]); q.m.setMatrixAt(i, M); }); q.m.instanceMatrix.needsUpdate = true; };
      put(pA, 0.08, TOP, 1); put(pB, HY + 0.06, TOP, d); put(pC, 0.08, mix(HY, 0.1, 1 - c) , c); for (const o of cB) o.visible = d > 0.3; for (const o of cC) o.visible = c > 0.3; cC[0].material.opacity = 0.3 * c;
      const q = 0.05 * Math.sin(t * 3); aA.set([SX, TOP + 0.95 + q, 0.05], [SX, TOP + 0.32 + q, 0.05]); aA.visible = false;
      // おす力の矢印：長さ＝のっている空気の量（この図の中での割合）
      const f = (1 - Math.exp(-(TOP - HY) / 1.9)) * Math.exp(-HY / 1.9) / (1 - Math.exp(-TOP / 1.9)), L = 1.5; aA.visible = true; aA.set([SX - 1.18, 0.05 + L + q * 0.3, 0.7], [SX - 1.18, 0.05, 0.7]); aB.visible = d > 0.3; const by = mix(HY, 0.05 + L * (1 - f), c); aB.set([MX - 1.15, by + L * f + q * 0.3, 0.75], [MX - 1.15, by, 0.75]); aC.visible = c > 0.4; aC.set([MX - 1.15, 0.05 + L * (1 - f), 0.75], [MX - 1.15, 0.05, 0.75]);
      p1.set(k === 0 ? '気圧' : k === 1 ? '気圧：高い' : '気圧'); p2.show = k > 0; p2.set(k === 1 ? '気圧：低い' : 'そろえた気圧'); p2.at(MX - 1.3, by + L * f + 0.12, 0.75); l1.show = k === 0; l2.show = k === 1; l3.show = k === 2 && c > 0.6; l4.show = k === 2; l5.show = k < 2; l6.show = k > 0;
    };
  },
});
