// 昼の長さ：解説の3D図解（①空を通る太陽の道 ②地球のかたむきと、東京が日なたにいる時間）。北緯35.7°・地軸のかたむき23.4°で計算
import { THREE, figure, ground, add, mat } from '../../assets/three/fig3d.js';
import { arrow } from '../../assets/three/anim3d.js';
import { earth, sunBall, house, tree, person } from '../../assets/three/kit3d.js';
const D = Math.PI / 180, LAT = 35.7 * D, TILT = 23.4 * D, TXT = ['約14時間35分', '約12時間', '約9時間45分'], NAME = ['夏至', '春分・秋分', '冬至'], COL = [0xe8743b, 0x4f9a5b, 0x3f7fc4];
const BM = (color, o = 1) => new THREE.MeshBasicMaterial({ color, transparent: o < 1, opacity: o, depthWrite: o === 1, toneMapped: false });

figure('fig3d-1', {
  bg: 0xdcebf5, fov: 32, size: 6, swing: 0.12, phMin: 0.02, cam: { tgt: [0, 1.02, 0], dist: 11.2, th: 0.5, ph: 0.4 }, auto: 8,
  steps: [
    { b: '夏至', note: '北寄りの東からのぼり、空の高い所を通って、北寄りの西へしずみます。道が長いので、昼も長くなります。' },
    { b: '春分・秋分', note: '真東からのぼって、真西へしずみます。昼と夜の長さは、ほぼ同じです。' },
    { b: '冬至', note: '南寄りの東からのぼり、低い所を通って、早くしずみます。道が短いので、昼も短くなります。' },
  ],
  build(s) {
    const R = 3.1; ground(s, { r: R + 0.35, color: 0xb9d3a4, edge: 0x8fae7a });
    const dome = new THREE.Mesh(new THREE.SphereGeometry(R, 48, 24, 0, Math.PI * 2, 0, Math.PI / 2), mat(0xffffff, { transparent: true, opacity: 0.13, side: THREE.DoubleSide, depthWrite: false, roughness: 0.3 })); s.scene.add(dome); const rim = new THREE.Mesh(new THREE.TorusGeometry(R, 0.018, 8, 100), BM(0x6d8796)); rim.rotation.x = Math.PI / 2; rim.position.y = 0.01; s.scene.add(rim);
    for (const [a, b] of [[[-R, 0.012, 0], [R, 0.012, 0]], [[0, 0.012, -R], [0, 0.012, R]]]) s.scene.add(new THREE.Line(new THREE.BufferGeometry().setFromPoints([new THREE.Vector3(...a), new THREE.Vector3(...b)]), new THREE.LineBasicMaterial({ color: 0x7f9a72 })));
    const h = house({ s: 0.42 }); h.position.set(-0.45, 0, -0.35); s.scene.add(h); const tr = tree({ h: 0.85 }); tr.position.set(0.75, 0, -0.55); s.scene.add(tr); const p = person({ h: 0.52, shirt: 0xd9483b }); p.position.set(0.25, 0, 0.45); s.scene.add(p);
    // 太陽の方向：東=+x、南=+z
    const dir = (dec, H) => new THREE.Vector3(-Math.cos(dec) * Math.sin(H), Math.sin(LAT) * Math.sin(dec) + Math.cos(LAT) * Math.cos(dec) * Math.cos(H), Math.sin(LAT) * Math.cos(dec) * Math.cos(H) - Math.cos(LAT) * Math.sin(dec));
    const P = [TILT, 0, -TILT].map((dec, i) => { const H0 = Math.acos(-Math.tan(LAT) * Math.tan(dec)), pts = []; for (let k = 0; k <= 60; k++) pts.push(dir(dec, -H0 + 2 * H0 * k / 60).multiplyScalar(R)); const c = new THREE.CatmullRomCurve3(pts), m = new THREE.Mesh(new THREE.TubeGeometry(c, 90, 0.05, 10), BM(COL[i], 0.95)); s.scene.add(m); return { dec, H0, m }; });
    const sb = sunBall({ r: 0.22 }); s.scene.add(sb); for (const [n, x, z] of [['東', R + 0.1, 0], ['西', -R - 0.1, 0], ['南', 0, R + 0.1], ['北', 0, -R - 0.1]]) s.label(n, [x, 0.02, z], { pri: 2 });
    const L = s.label('', [0, 0, 0], { acc: true, pri: 3 }), v = new THREE.Vector3(); s.sun.shadow.camera.left = s.sun.shadow.camera.bottom = -4; s.sun.shadow.camera.right = s.sun.shadow.camera.top = 4;
    return () => {
      const i = s.step, q = P[i]; P.forEach((w, j) => { w.m.material.opacity = j === i ? 0.95 : 0.2; });
      const k = (0.18 + s.st / 7.5) % 1, H = -q.H0 + 2 * q.H0 * k; v.copy(dir(q.dec, H)); sb.position.copy(v).multiplyScalar(R); s.sun.position.copy(v).multiplyScalar(9); s.sun.position.y = Math.max(0.35, s.sun.position.y); s.sun.intensity = 0.5 + 2.2 * Math.min(1, v.y * 2.4); s.hemi.intensity = 1.1 + 0.5 * Math.min(1, v.y * 2);
      const n = dir(q.dec, 0).multiplyScalar(R); L.at(n.x, n.y + 0.3, n.z); L.set(NAME[i] + '：昼は' + TXT[i]);
    };
  },
});

figure('fig3d-2', {
  bg: 0x0c1428, fov: 32, size: 6, swing: 0.1, shadows: false, phMin: 0, cam: { tgt: [-0.45, 0.05, 0], dist: 9.2, th: 0.35, ph: 0.35 }, auto: 9,
  steps: [
    { b: '夏至', note: '北半球が太陽の側にかたむくので、東京は1日のうち長い時間、日の当たる側にいます。', cam: { tgt: [-0.45, 0.05, 0], dist: 8.8, th: 0, ph: 1.2 } },
    { b: '春分・秋分', note: 'どちらの側にもかたむきません。昼の部分と夜の部分が、ほぼ半分ずつです。' },
    { b: '冬至', note: '北半球が太陽と反対の側にかたむくので、日の当たる側にいる時間が短くなります。' },
  ],
  build(s) {
    const R = 1.6; s.hemi.intensity = 0.42; s.sun.position.set(-12, 0, 0); s.sun.intensity = 3.4;
    const n = 260, a = new Float32Array(n * 3); for (let i = 0; i < n; i++) { const u = Math.random() * 2 - 1, f = Math.random() * 6.283, q = Math.sqrt(1 - u * u); a.set([50 * q * Math.cos(f), 50 * u, 50 * q * Math.sin(f)], i * 3); } const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(a, 3)); s.scene.add(new THREE.Points(g, new THREE.PointsMaterial({ color: 0xb9c8f0, size: 1.7, sizeAttenuation: false, transparent: true, opacity: 0.6 })));
    const tilt = new THREE.Group(), spin = new THREE.Group(), e = earth({ r: R }); s.scene.add(tilt); tilt.add(spin); spin.add(e); const ax = new THREE.Mesh(new THREE.CylinderGeometry(0.022, 0.022, R * 2.75, 10), BM(0xe6edf5)); tilt.add(ax);
    const U = (139.7 + 180) / 360 * Math.PI * 2, pin = new THREE.Group(); pin.position.set(-Math.cos(U) * Math.cos(LAT) * R, Math.sin(LAT) * R, Math.sin(U) * Math.cos(LAT) * R); spin.add(pin); const pm = BM(0xff4d4d), dot = new THREE.Mesh(new THREE.SphereGeometry(0.1, 22, 16), pm); pin.add(dot);
    // 東京が1日で回る道：小さな玉で、昼＝金色・夜＝青
    const N = 96, ring = new THREE.InstancedMesh(new THREE.SphereGeometry(0.036, 10, 8), BM(0xffffff), N), M = new THREE.Matrix4(), c1 = new THREE.Color(0xffc933), c2 = new THREE.Color(0x5b86d6), v = new THREE.Vector3(); ring.frustumCulled = false; for (let i = 0; i < N; i++) { const f = i / N * 6.2832; M.setPosition(Math.cos(f) * Math.cos(LAT) * R * 1.012, Math.sin(LAT) * R * 1.012, Math.sin(f) * Math.cos(LAT) * R * 1.012); ring.setMatrixAt(i, M); ring.setColorAt(i, c1); } tilt.add(ring);
    const term = new THREE.Mesh(new THREE.TorusGeometry(R * 1.012, 0.014, 8, 100), BM(0xffffff, 0.65)); term.rotation.y = Math.PI / 2; s.scene.add(term);
    for (const z of [-0.9, 0, 0.9]) { const w = arrow(0xffc447, 0.045).set([-3.55, 0, z], [-2.35, 0, z]); w.mat.emissive.set(0xffa51f); s.scene.add(w); } s.label('太陽の光', [-2.95, 0, -1.45], { pri: 2 }); s.label('夜の側', [1.45, 0, 1.95], { dk: true }); s.label('昼の側', [-1.45, 0, 1.95]);
    const LN = s.label('北極', [0, 0, 0], { pri: 1 }), LT = s.label('東京', [0, 0.1, 0], { obj: pin, pri: 4 }), LD = s.label('', [-0.2, 0, -2.0], { acc: true, pri: 5 }), Y = new THREE.Vector3(0, 1, 0), A = new THREE.Vector3(); let az = 0;
    return (t, dt) => {
      const i = s.step; az += (i * Math.PI / 2 - az) * Math.min(1, dt * 2.6); A.set(-Math.sin(TILT) * Math.cos(az), Math.cos(TILT), Math.sin(TILT) * Math.sin(az)); tilt.quaternion.setFromUnitVectors(Y, A); spin.rotation.y = t * 0.8; tilt.updateWorldMatrix(true, true);
      for (let j = 0; j < N; j++) { const f = j / N * 6.2832; v.set(Math.cos(f) * Math.cos(LAT), Math.sin(LAT), Math.sin(f) * Math.cos(LAT)).applyQuaternion(tilt.quaternion); ring.setColorAt(j, v.x < 0 ? c1 : c2); } ring.instanceColor.needsUpdate = true;
      pin.getWorldPosition(v); LT.set(v.x < 0 ? '東京：昼' : '東京：夜'); LT.show = v.clone().sub(s.camera.position).dot(v) < 0; LN.at(A.x * R * 1.36, A.y * R * 1.36, A.z * R * 1.36); LD.set(NAME[i] + '：東京の昼は' + TXT[i]);
    };
  },
});
