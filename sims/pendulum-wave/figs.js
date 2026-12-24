// 振り子の波：解説の3D図解。60秒に 51,52,…,65 回往復する15個（ページの計算と同じ）
import { THREE, figure, ground, add, mat } from '../../assets/three/fig3d.js';
const N = 15, G = 9.8, TAU = Math.PI * 2, A = 0.42;                       // A＝ふれはばの角度（ラジアン・模式）
const L = i => G * (60 / (51 + i) / TAU) ** 2 * 9;                         // 長さ（9倍に拡大して表示）
const TIMES = [0, 7.5, 15, 30, 60];
figure('fig3d-1', {
  bg: 0x0e1826, size: 6, fov: 30, hemi: 1.1, sunI: 2.4, swing: 0.1, phMin: 0,
  cam: { tgt: [0, 1.5, 0], dist: 12.5, th: 0.62, ph: 0.3 }, auto: 7,
  steps: [
    { b: '出発', note: 'いっせいに手をはなした瞬間。15個がまっすぐ1列にそろっています。', cam: { tgt: [0, 1.5, 0], dist: 12.5, th: 0.62, ph: 0.3 } },
    { b: '7.5秒後', note: '真上から見た所。となりとのずれが少しずつ積み重なり、なめらかな波の形になります。', cam: { tgt: [0, 1.2, 0], dist: 13.6, th: 0.02, ph: 1.42 } },
    { b: '15秒後', note: 'ずれがもっと大きくなり、4個ごとに同じ形がくり返します。', cam: { tgt: [0, 1.2, 0], dist: 13.6, th: 0.02, ph: 1.42 } },
    { b: '30秒後', note: 'となりどうしが、ちょうど逆の側にいます。2列に分かれて見えます。', cam: { tgt: [0, 1.3, 0], dist: 12.5, th: 0.5, ph: 0.62 } },
    { b: '60秒後', note: '全部の振り子が整数回ふれ終わるので、また1列にそろいます。', cam: { tgt: [0, 1.5, 0], dist: 12.5, th: 0.62, ph: 0.3 } },
  ],
  build(s) {
    ground(s, { r: 5.2, color: 0x223247, edge: 0x18263a });
    const H = 3.55, z = i => (i - (N - 1) / 2) * 0.46, wood = mat(0xb98a5a, { roughness: 0.55 });
    add(s, new THREE.BoxGeometry(0.16, 0.16, 7.2), wood, [0, H + 0.05, 0]);
    for (const e of [-1, 1]) for (const x of [-1, 1]) { const p = add(s, new THREE.CylinderGeometry(0.06, 0.07, H * 1.05, 14), wood, [x * 0.62, H / 2, e * 3.5]); p.rotation.z = x * 0.35 / 1; }
    const ball = new THREE.SphereGeometry(0.2, 26, 20), line = new THREE.CylinderGeometry(0.011, 0.011, 1, 6), c = new THREE.Color(), P = [], shadowM = new THREE.LineBasicMaterial({ color: 0x7fe3d2, transparent: true, opacity: 0.85 });
    for (let i = 0; i < N; i++) {
      const g = new THREE.Group(), l = L(i); g.position.set(0, H, z(i)); s.scene.add(g);
      c.setHSL(0.46 + i / N * 0.42, 0.62, 0.6); add(s, ball, mat(c.getHex(), { roughness: 0.25, metalness: 0.15 }), [0, -l, 0], g); const w = add(s, line, 0xdfe8ee, [0, -l / 2, 0], g); w.scale.y = l; P.push({ g, l, w: TAU * (51 + i) / 60 });
    }
    const pos = new Float32Array(N * 3), geo = new THREE.BufferGeometry(); geo.setAttribute('position', new THREE.BufferAttribute(pos, 3)); const wave = new THREE.Line(geo, shadowM); wave.frustumCulled = false; s.scene.add(wave);   // おもりを結ぶ線＝波の形
    s.label('長い＝ゆっくり', [0, 3.95, z(0)]); s.label('短い＝速い', [0, 3.95, z(N - 1)]);
    let t0 = 0; s.onStep = i => { t0 = i ? TIMES[i] - 0.7 : -0.8; };
    return () => {
      const T = Math.max(0, t0 + s.st * 0.55);                              // ゆっくり再生
      P.forEach((p, i) => { const a = A * Math.cos(p.w * T); p.g.rotation.z = a; pos[i * 3] = Math.sin(a) * p.l; pos[i * 3 + 1] = H - Math.cos(a) * p.l; pos[i * 3 + 2] = z(i); });
      geo.attributes.position.needsUpdate = true;
    };
  },
});
