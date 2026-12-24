// 原子の構造と電子配置：解説の3D図解。1枚目＝電子殻を球の殻として見せ、定員 2n² を数で見る／2枚目＝原子を球場の大きさにしたときの原子核（10万分の1＝1mm）
import { THREE, figure, mat, add } from '../../assets/three/fig3d.js';
import { person } from '../../assets/three/kit3d.js';
const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), TAU = Math.PI * 2;
const lerp = (a, b, k) => a + (b - a) * k, clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), sm = (a, b, x) => { x = clamp((x - a) / (b - a)); return x * x * (3 - 2 * x); };
const _m = new THREE.Matrix4();

figure('fig3d-1', {
  bg: 0x0d1730, fov: 30, shadows: false, hemi: 1.5, sunI: 2.3, swing: 0.18, phMin: -0.3,
  cam: { tgt: [0, 0, 0], dist: 6, th: 0.3, ph: 0.25 }, auto: 6,
  steps: [
    { b: 'K殻', note: 'いちばん内側のK殻（n＝1）に入れる電子は、2×1²＝2個まで。', cam: { tgt: [0, 0, 0], dist: 6.2, th: 0.3, ph: 0.25 } },
    { b: 'L殻', note: '2番目のL殻（n＝2）は、2×2²＝8個まで。', cam: { tgt: [0, 0, 0], dist: 9.6, th: 0.4, ph: 0.28 } },
    { b: 'M殻', note: '3番目のM殻（n＝3）は、2×3²＝18個まで。', cam: { tgt: [0, 0, 0], dist: 13.6, th: 0.5, ph: 0.3 } },
    { b: 'N殻', note: '4番目のN殻（n＝4）は、2×4²＝32個まで。外側の殻ほど大きく、たくさんの電子が入れます。', cam: { tgt: [0, 0, 0], dist: 18.8, th: 0.6, ph: 0.32 } },
  ],
  build(s) {
    const RS = [1.05, 2.0, 3.0, 4.05], CAP = [2, 8, 18, 32], COL = [0xffc14d, 0x5fd08a, 0x58b4ff, 0xc58bff], shells = [];
    // 原子核（陽子＝赤、中性子＝灰色）
    const nuc = new THREE.Group(); s.scene.add(nuc); for (let i = 0; i < 24; i++) { const y = 1 - 2 * (i + 0.5) / 24, a = i * 2.39996, r = Math.sqrt(1 - y * y), k = 0.24 + 0.05 * (i % 3); const m = new THREE.Mesh(new THREE.SphereGeometry(0.115, 14, 10), mat(i % 2 ? 0xe8584a : 0xb9c0c8, { roughness: 0.35 })); m.position.set(r * Math.cos(a) * k, y * k, r * Math.sin(a) * k); nuc.add(m); }
    // 殻：手前の4分の1を切り取って、中の殻が見えるようにする
    RS.forEach((R, i) => {
      const g = new THREE.Group(); s.scene.add(g); const CUT = Math.PI * 0.62, m = mat(COL[i], { transparent: true, opacity: 0.2, side: THREE.DoubleSide, depthWrite: false, roughness: 0.25 }); const sh = new THREE.Mesh(new THREE.SphereGeometry(R, 60, 40, Math.PI / 2 + CUT / 2 + 0.25, TAU - CUT), m); sh.renderOrder = 4 - i; g.add(sh);
      const em = new THREE.MeshBasicMaterial({ color: COL[i], transparent: true, opacity: 0.8 }); for (const e of [-1, 1]) { const c = new THREE.Mesh(new THREE.TorusGeometry(R, 0.014 + 0.004 * i, 8, 60, Math.PI), em); c.rotation.order = 'YXZ'; c.rotation.set(0, 0.25 * -1 + Math.PI / 2 + e * CUT / 2 + (e > 0 ? 0 : 0), -Math.PI / 2); g.add(c); }
      const n = CAP[i], E = new THREE.InstancedMesh(new THREE.SphereGeometry(0.115 + 0.02 * i, 18, 13), mat(new THREE.Color(COL[i]).lerp(new THREE.Color(0xffffff), 0.35).getHex(), { roughness: 0.25, emissive: COL[i], emissiveIntensity: 0.45 }), n); E.frustumCulled = false; const eg = new THREE.Group(); eg.add(E); g.add(eg);
      const D = Array.from({ length: n }, (_, j) => { const y = n === 2 ? 0 : 1 - 2 * (j + 0.5) / n, a = n === 2 ? j * Math.PI + 0.5 : j * 2.39996, r = Math.sqrt(1 - y * y); return V(r * Math.cos(a) * R, y * R, r * Math.sin(a) * R); }); shells.push({ g, sh, em, E, D, eg, n, z: 0, m });
    });
    const LN = s.label('原子核', [0, 0.35, 0]), NAMES = ['K殻', 'L殻', 'M殻', 'N殻'], LS = RS.map((R, i) => s.label(NAMES[i] + ' 2', [0, 0, 0], { acc: false })); const LB = s.label('', [0, 0, 0], { acc: true });
    let last = '';
    return (t, dt) => {
      nuc.rotation.set(t * 0.3, t * 0.4, 0); const k = s.step, st = s.st;
      shells.forEach((o, i) => { const on = i <= k ? 1 : 0; o.z += (on - o.z) * Math.min(1, dt * 5); o.g.visible = o.z > 0.02; o.g.scale.setScalar(lerp(0.75, 1, o.z)); o.m.opacity = (i === k ? 0.26 : 0.1) * o.z; o.em.opacity = (i === k ? 0.95 : 0.4) * o.z; o.eg.rotation.y = t * 0.22 * (i % 2 ? -1 : 1);
        const cnt = i < k ? o.n : i === k ? Math.min(o.n, (st - 0.5) / 2.2 * o.n) : 0; for (let j = 0; j < o.n; j++) { const q = clamp(cnt - j), z = q <= 0 ? 0.0001 : q < 1 ? q * 1.25 : 1; _m.makeScale(z, z, z); _m.setPosition(o.D[j]); o.E.setMatrixAt(j, _m); } o.E.instanceMatrix.needsUpdate = true;
        LS[i].show = i < k; const R = RS[i], q = [[0, -1.35], [0.95, -0.55], [-1.0, 0.6]][i] || [0, 0]; LS[i].at(R * q[0], R * q[1], 0); LS[i].set(NAMES[i] + ' ' + o.n + '個'); if (i === k) { const x = NAMES[i] + ' ' + Math.max(0, Math.floor(cnt)) + '個 / 定員' + o.n + '個'; if (x !== last) { LB.set(x); last = x; } LB.at(0, R + 0.12, 0); } });
      LN.show = k < 2;
    };
  },
});

figure('fig3d-2', {
  bg: 0xbfe0f2, fov: 32, near: 0.008, far: 1200, shadows: false, hemi: 1.7, sunI: 2.2, swing: 0.1, phMin: 0.03,
  cam: { tgt: [0, 6, 0], dist: 190, th: 0.4, ph: 0.4 }, auto: 7,
  steps: [
    { b: '原子＝球場', note: '原子を、直径100mの球（球場くらい）まで大きくしたとします。青い球の全体が、1個の原子です。', cam: { tgt: [0, 8, 0], dist: 200, th: 0.4, ph: 0.36 } },
    { b: 'まん中へ', note: '原子核は、そのまん中にあります。人の大きさまで近づいても、まだ見えません。', cam: { tgt: [0.15, 1.05, 0], dist: 5.2, th: 0.35, ph: 0.12 } },
    { b: '1mmの粒', note: '1円玉の上の、赤い1mmの粒。これが原子核です。原子の10万分の1ほどの大きさしかありません。', cam: { tgt: [0, 0.9035, 0], dist: 0.062, th: 0.35, ph: 0.5 } },
  ],
  build(s) {
    const g = s.scene, disc = (r, c, y, th0 = 0, th1 = TAU) => { const m = new THREE.Mesh(new THREE.CircleGeometry(r, 72, th0, th1), mat(c, { roughness: 0.95 })); m.rotation.x = -Math.PI / 2; m.position.y = y; g.add(m); return m; };
    // 球場（1＝1m）。まん中が原子の中心
    disc(420, 0xcfd8cf, -1.2); disc(76, 0x5fa35a, -0.0); for (let i = 0; i < 6; i++) { const r = new THREE.Mesh(new THREE.RingGeometry(8 + i * 11, 13.5 + i * 11, 72), mat(0x6cb066, { roughness: 0.95 })); r.rotation.x = -Math.PI / 2; r.position.y = 0.0 + 0.001; r.material.polygonOffset = true; r.material.polygonOffsetFactor = -2; r.material.polygonOffsetUnits = -8; g.add(r); }
    const HP = V(0, 0, 58), dirt = disc(30, 0xc49a6a, 0.002, Math.PI / 4, Math.PI / 2); dirt.position.z = HP.z; dirt.material.polygonOffset = true; dirt.material.polygonOffsetFactor = -4; dirt.material.polygonOffsetUnits = -30; dirt.renderOrder = 1;
    const di = new THREE.Mesh(new THREE.PlaneGeometry(19, 19), mat(0x6cb066, { roughness: 0.95, polygonOffset: true, polygonOffsetFactor: -6, polygonOffsetUnits: -60 })); di.rotation.set(-Math.PI / 2, 0, Math.PI / 4); di.position.set(0, 0.003, HP.z - 15.5); di.renderOrder = 2; g.add(di);
    // 観客席（段）と照明
    const P = []; for (let i = 0; i <= 7; i++) { P.push(new THREE.Vector2(77 + i * 4, 2 + i * 2.1), new THREE.Vector2(81 + i * 4, 2 + i * 2.1)); } P.push(new THREE.Vector2(109, 0), new THREE.Vector2(77, 0)); g.add(new THREE.Mesh(new THREE.LatheGeometry(P, 90), mat(0xdfe5ea, { side: THREE.DoubleSide, flatShading: true })));
    const seat = new THREE.InstancedMesh(new THREE.BoxGeometry(1.6, 1.4, 1.2), mat(0xffffff), 1400), c = new THREE.Color(), PAL = [0x2f6fb5, 0xe2574c, 0xf2c14a, 0xffffff, 0x3f9d5a]; let n = 0; for (let i = 0; i < 7; i++) for (let j = 0; j < 200; j++) { const a = j / 200 * TAU + i * 0.01, r = 80 + i * 4; const q = new THREE.Quaternion().setFromAxisAngle(V(0, 1, 0), -a + Math.PI / 2); _m.compose(V(r * Math.cos(a), 2.8 + i * 2.1, r * Math.sin(a)), q, V(1, 1, 1)); seat.setMatrixAt(n, _m); seat.setColorAt(n++, c.set(PAL[(j * 7 + i * 3) % 5]).multiplyScalar(0.9)); } seat.frustumCulled = false; g.add(seat);
    for (let i = 0; i < 6; i++) { const a = i / 6 * TAU + 0.5, x = 112 * Math.cos(a), z = 112 * Math.sin(a); add(s, new THREE.CylinderGeometry(0.7, 1, 38, 10), 0x9aa6b0, [x, 19, z]); const b = add(s, new THREE.BoxGeometry(12, 7, 1.4), mat(0xfff6d8, { emissive: 0xffe9a8, emissiveIntensity: 0.5 }), [x, 40, z]); b.lookAt(0, 0, 0); }
    // 原子＝直径100mの球（半径50）。中心は台の上
    const CY = 0.9035, ball = new THREE.Mesh(new THREE.SphereGeometry(50, 64, 44), mat(0x2f8fe0, { transparent: true, opacity: 0.2, depthWrite: false, roughness: 0.15 })), back = new THREE.Mesh(ball.geometry, mat(0x2f8fe0, { transparent: true, opacity: 0.16, depthWrite: false, side: THREE.BackSide })); ball.position.y = back.position.y = CY; ball.renderOrder = 6; back.renderOrder = 5; g.add(back, ball); const eq = new THREE.Mesh(new THREE.TorusGeometry(50, 0.35, 8, 120), new THREE.MeshBasicMaterial({ color: 0x1f6fc0 })); eq.rotation.x = Math.PI / 2; eq.position.y = CY; g.add(eq);
    // 台・1円玉・1mmの粒・人
    add(s, new THREE.CylinderGeometry(0.17, 0.2, 0.9, 40), 0xf2f4f6, [0, 0.45, 0]); const al = mat(0xd3d8dc, { metalness: 0.35, roughness: 0.42 }), coin = add(s, new THREE.CylinderGeometry(0.01, 0.01, 0.0015, 72), al, [0, 0.90175, 0]); const rim = add(s, new THREE.TorusGeometry(0.0094, 0.00035, 10, 80), al, [0, 0.9025, 0]); rim.rotation.x = Math.PI / 2; void coin;
    const cv = document.createElement('canvas'); cv.width = cv.height = 256; const x2 = cv.getContext('2d'); x2.fillStyle = '#d3d8dc'; x2.fillRect(0, 0, 256, 256); x2.strokeStyle = '#9aa3aa'; x2.lineWidth = 7; x2.beginPath(); x2.arc(128, 128, 74, 0, TAU); x2.stroke(); x2.fillStyle = '#8f999f'; x2.font = 'bold 104px system-ui, sans-serif'; x2.textAlign = 'center'; x2.textBaseline = 'middle'; x2.fillText('1', 128, 134); const tx = new THREE.CanvasTexture(cv); tx.colorSpace = THREE.SRGBColorSpace; tx.anisotropy = 4; const face = new THREE.Mesh(new THREE.CircleGeometry(0.0092, 60), new THREE.MeshStandardMaterial({ map: tx, roughness: 0.45, metalness: 0.2 })); face.rotation.x = -Math.PI / 2; face.position.y = 0.90253; g.add(face);
    const grain = new THREE.Mesh(new THREE.SphereGeometry(0.0005, 26, 20), mat(0xe03a2e, { roughness: 0.3, emissive: 0x7a120a, emissiveIntensity: 0.5 })); grain.position.set(0, 0.90305, 0); g.add(grain);
    const pe = person({ shirt: 0xf08a3c }); pe.position.set(-0.75, 0, -0.1); pe.rotation.y = 1.25; g.add(pe); pe.userData.part.armR.rotation.x = -0.9;
    const L0 = s.label('原子（直径100m）', [0, 54, 0], { acc: true }), L1 = s.label('原子核はまん中', [0, 1, 0]), L2 = s.label('この台の上', [0, 1.02, 0], { acc: true }), L3 = s.label('原子核（1mm）', [0, 0.9062, 0], { acc: true }), L4 = s.label('1円玉', [0.0075, 0.9015, 0.0105]);
    return t => { const k = s.step, d = s.cam.dist; L0.show = L1.show = d > 60; L2.show = k === 1 && d < 12; L3.show = L4.show = k === 2 && d < 0.3; ball.visible = back.visible = d > 55; eq.visible = d > 20; pe.visible = d > 0.6; pe.userData.part.head.rotation.x = 0.35; pe.userData.part.body.scale.y = 1 + 0.01 * Math.sin(t * 2); eq.material.color.setHSL(0.58, 0.7, 0.45 + 0.06 * Math.sin(t * 2)); };
  },
});
