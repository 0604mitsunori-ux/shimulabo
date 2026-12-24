// 渋滞：解説の3D図解（1台のブレーキが後ろへ伝わる）。車の動きは、このページのシミュと同じ形の式（最適速度モデル）で計算
import { THREE, figure, mat, add } from '../../assets/three/fig3d.js';
import { arrow } from '../../assets/three/anim3d.js';
import { car } from '../../assets/three/kit3d.js';
const cl = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x)), VM = Math.tanh(6) + Math.tanh(2), Vopt = h => Math.tanh(h - 2) + Math.tanh(2);
const DT = 0.02, REC = 0.1, TB = 1.2, BR = 6;           // BR＝はじめにブレーキをふむ車（前から何台目か）
// 全部の車の動きを先に計算して、0.1ごとに書きとめておく
function run(h0, n, T, x0) {
  const c = Array.from({ length: n }, (_, i) => ({ x: x0 + (BR - i) * h0, v: Vopt(h0) })), out = [], v0 = Vopt(h0), a = new Float32Array(n);
  for (let k = 0; k <= T / DT; k++) {
    if (k % 5 === 0) out.push(c.map(q => [q.x, q.v / v0]));
    for (let i = 1; i < n; i++) a[i] = 0.6 * (Vopt(c[i - 1].x - c[i].x) - c[i].v); const t = k * DT;
    for (let i = 0; i < n; i++) { const q = c[i], o = q.v; q.v = Math.max(0, q.v + a[i] * DT); if (i === BR && t > TB && t < TB + 2.5) q.v = Math.max(v0 * 0.58, Math.min(q.v, o - 0.6 * DT)); q.x += q.v * DT; }
  }
  return out;
}
figure('fig3d-1', {
  bg: 0xd6e8f2, size: 9, fov: 30, swing: 0.05, phMin: 0.05, fog: [20, 44], cam: { tgt: [1.7, 0.05, 0], dist: 9.6, th: -0.86, ph: 0.34 }, auto: 9,
  steps: [
    { b: 'はじめ', note: '車の間がせまい道。1台が、ほんの少しブレーキをふみました。', cam: { tgt: [1.7, 0.05, 0], dist: 9.6, th: -0.86, ph: 0.34 }, sec: 6 },
    { b: '後ろへ伝わる', note: '後ろの車は、前がおそくなってから、少し強めにブレーキをふみます。それが次々と後ろへ伝わり、赤いかたまり（渋滞）になります。', cam: { tgt: [-0.1, 0.05, 0], dist: 9.8, th: -0.86, ph: 0.34 }, sec: 10 },
    { b: '車間が広いと', note: '同じようにブレーキをふんでも、車の間が広いと、後ろの車は少し速さを落とすだけ。波は消えていきます。', cam: { tgt: [1.9, 0.05, 0], dist: 9.8, th: -0.86, ph: 0.34 }, sec: 9 },
  ],
  build(s) {
    const g = add(s, new THREE.BoxGeometry(90, 0.2, 60), 0x9fbf86, [0, -0.13, 0]); g.castShadow = false; const rd = add(s, new THREE.BoxGeometry(90, 0.04, 2), 0x5f6770, [0, 0, 0]); rd.castShadow = false;
    const M = new THREE.Matrix4(), Q = new THREE.Quaternion(), S = new THREE.Vector3(), P = new THREE.Vector3(), inst = (geo, m, n, sh = true) => { const o = new THREE.InstancedMesh(geo, m, n); o.castShadow = sh; o.receiveShadow = true; o.frustumCulled = false; s.scene.add(o); return o; };
    for (const z of [-0.86, 0.86]) { const l = add(s, new THREE.BoxGeometry(90, 0.045, 0.05), 0xffffff, [0, 0.002, z]); l.castShadow = false; }
    const rail = add(s, new THREE.BoxGeometry(90, 0.1, 0.05), mat(0xe6eaed, { metalness: 0.3, roughness: 0.4 }), [0, 0.3, -1.25]), post = inst(new THREE.BoxGeometry(0.06, 0.34, 0.06), mat(0xc8d0d5), 60); rail.receiveShadow = true; for (let i = 0; i < 60; i++) { M.makeTranslation(-45 + i * 1.5, 0.16, -1.25); post.setMatrixAt(i, M); }
    const TN = 46, tr = inst(new THREE.CylinderGeometry(0.09, 0.13, 0.7, 8), mat(0x8a6242), TN), lf = inst(new THREE.IcosahedronGeometry(0.62, 2), mat(0x6a9b57), TN), lf2 = inst(new THREE.IcosahedronGeometry(0.44, 2), mat(0x7fae66), TN); let sd = 7; const rnd = () => (sd = sd * 16807 % 2147483647) / 2147483647;
    for (let i = 0; i < TN; i++) { const x = -30 + i * 1.5 + rnd(), z = -2.8 - rnd() * 6.5, k = 0.7 + rnd() * 0.6; M.makeScale(k, k, k); M.setPosition(x, 0.3 * k, z); tr.setMatrixAt(i, M); M.setPosition(x, 1.05 * k, z); lf.setMatrixAt(i, M); M.setPosition(x + 0.36 * k, 0.8 * k, z + 0.22 * k); lf2.setMatrixAt(i, M); }
    for (const [x, z, r] of [[-14, -22, 7], [2, -26, 9], [17, -21, 7]]) { const h = add(s, new THREE.SphereGeometry(r, 32, 16), 0x86ab78, [x, -r * 0.55, z]); h.castShadow = false; }
    // 車（同じ部品をまとめて描く）
    const N = 34, SC = 0.215, base = car({ color: 0xffffff }); base.updateMatrixWorld(true); const parts = []; base.traverse(o => { if (o.isMesh) parts.push(o); });
    const lamp = o => o.position.x < -1.8, IM = parts.map((o, i) => { const body = o.material.color.getHex() === 0xffffff, m = inst(o.geometry, lamp(o) ? new THREE.MeshBasicMaterial({ color: 0xffffff }) : o.material, N, i < 3); m.userData = { L: o.matrixWorld.clone(), body, lamp: lamp(o) }; return m; }), C = new THREE.Color(), cG = new THREE.Color(0x23a86b), cY = new THREE.Color(0xf2b22e), cR = new THREE.Color(0xe0332f), lOff = new THREE.Color(0x8a2a24), lOn = new THREE.Color(0xff3a2a);
    const D = [run(2.3, N, 34, 1.4), run(4, N, 22, -4.2)], X = new Float32Array(N), VR = new Float32Array(N), PV = new Float32Array(N).fill(1);
    const af = arrow(0x2b6a86, 0.08), ab = arrow(0xd6352b, 0.1); s.scene.add(af, ab);
    const l0 = s.label('少しブレーキ', [0, 0, 0], { acc: true }), l1 = s.label('渋滞の波は 後ろへ', [0, 0, 0], { acc: true }), l2 = s.label('車は 前へ', [0, 0, 0]), l3 = s.label('もう波は小さい', [0, 0, 0], { acc: true }); let wx = 0;
    return (t, dt) => {
      const k = s.step, W = k === 2 ? 1 : 0, [a, b, sp] = [[0, 9.5, 1.7], [13.5, 33, 2.0], [0, 17, 1.9]][k], q = a + (s.st * sp) % (b - a), d = D[W], i0 = Math.min(d.length - 2, Math.floor(q / REC)), f = q / REC - i0; let lo = 9, lx = 0, lw = 0;
      for (let i = 0; i < N; i++) {
        const A = d[i0][i], B = d[i0 + 1][i], x = A[0] + (B[0] - A[0]) * f, r = A[1] + (B[1] - A[1]) * f, dec = (B[1] - A[1]) / REC; X[i] = x; VR[i] = r; if (r < 0.62 && x > -14 && x < 9) { const w = (0.62 - r) ** 2; lx += x * w; lw += w; } lo = Math.min(lo, r);
        C.copy(cG); if (r < 0.9) C.lerp(cY, cl((0.9 - r) / 0.22)); if (r < 0.62) C.lerp(cR, cl((0.62 - r) / 0.12));
        for (const m of IM) { M.makeScale(SC, SC, SC); M.setPosition(x, 0.02, 0); M.multiply(m.userData.L); m.setMatrixAt(i, M); if (m.userData.body) m.setColorAt(i, C); else if (m.userData.lamp) m.setColorAt(i, dec < -0.03 ? lOn : lOff); }
      }
      for (const m of IM) { m.instanceMatrix.needsUpdate = true; if (m.instanceColor) m.instanceColor.needsUpdate = true; }
      l0.show = k !== 1 && q > TB && q < TB + (k ? 6 : 8); l0.at(X[BR], 0.42, 0); const wv = k === 1 && lw > 0; if (wv) { const x = lx / lw; wx = Math.abs(wx - x) > 5 ? x : wx + (x - wx) * Math.min(1, dt * 3 + (dt ? 0 : 1)); }
      ab.visible = l1.show = wv; ab.set([wx + 1.0, 0.85, 0], [wx - 1.7, 0.85, 0]); l1.at(wx - 0.2, 1.08, 0); af.set([wx - 1.4, 0.05, 1.5], [wx + 1.2, 0.05, 1.5]); af.visible = l2.show = wv; l2.at(wx - 0.2, -0.62, 2.0);
      l3.show = k === 2 && q > 9; l3.at(X[BR + 3], 0.42, 0);
    };
  },
});
