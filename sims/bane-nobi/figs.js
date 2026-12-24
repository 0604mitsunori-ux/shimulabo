// ばねののび：解説の3D図解（重さは場所で変わる・質量は変わらない）。値は本文の早見表と同じ：ばねA＝1 Nで5 cm、月の重さ＝地球の約6分の1
import { THREE, figure, mat, add } from '../../assets/three/fig3d.js';
import { tree } from '../../assets/three/kit3d.js';
let seed = 19; const rnd = () => (seed = seed * 16807 % 2147483647) / 2147483647;
// のびちぢみするばね（1まきごとの間かくが同じだけ広がる）
function spring(s, parent, { r = 0.2, w = 0.028, turns = 11, color = 0x9fb4c2 } = {}) {
  const N = turns * 20, K = 8, g = new THREE.BufferGeometry(), P = new Float32Array((N + 1) * K * 3), I = []; for (let i = 0; i < N; i++) for (let j = 0; j < K; j++) { const a = i * K + j, b = i * K + (j + 1) % K; I.push(a, b, a + K, b, b + K, a + K); }
  g.setAttribute('position', new THREE.BufferAttribute(P, 3)); g.setIndex(I); const m = add(s, g, mat(color, { metalness: 0.45, roughness: 0.32 }), [0, 0, 0], parent); m.frustumCulled = false;
  m.userData.set = L => { const n = new THREE.Vector3(), b = new THREE.Vector3(), T = new THREE.Vector3(); for (let i = 0; i <= N; i++) { const u = i / N, a = u * turns * Math.PI * 2, e = Math.min(1, Math.min(u, 1 - u) * turns * 1.4), R = r * e, c = Math.cos(a), q = Math.sin(a); T.set(-r * q, -L / (turns * Math.PI * 2), r * c).normalize(); n.set(c, 0, q); b.crossVectors(T, n).normalize(); for (let j = 0; j < K; j++) { const f = j / K * Math.PI * 2, x = Math.cos(f) * w, y = Math.sin(f) * w; P.set([R * c + n.x * x + b.x * y, -L * u + n.y * x + b.y * y, R * q + n.z * x + b.z * y], (i * K + j) * 3); } } g.attributes.position.needsUpdate = true; g.computeVertexNormals(); };
  return m;
}
figure('fig3d-1', {
  bg: 0x16233b, size: 6, fov: 28, hemi: 1.5, sunI: 2.4, swing: 0.05, phMin: 0.02, cam: { tgt: [0, 1.5, 0], dist: 9.7, th: 0, ph: 0.12 }, auto: 9,
  steps: [
    { b: 'ばねではかる', note: '同じおもりなのに、月ではばねののびが約6分の1。月は物を引く力（重力）が小さいので、おもりの「重さ」が軽くなるからです。' },
    { b: 'てんびんではかる', note: 'てんびんは、地球でも月でもつり合います。おもりも分銅も、同じ割合で軽くなるからです。物そのものの量（質量）は、どこでも変わりません。' },
  ],
  ctl: [{ id: 'n', label: 'おもりの質量', min: 100, max: 300, step: 100, val: 300, fmt: v => v + ' g' }],
  build(s) {
    const st = new THREE.InstancedMesh(new THREE.SphereGeometry(0.03, 6, 5), new THREE.MeshBasicMaterial({ color: 0xffffff }), 120), M = new THREE.Matrix4(); for (let i = 0; i < 120; i++) { const k = 0.5 + rnd() * 1.2; M.makeScale(k, k, k); M.setPosition((rnd() - 0.5) * 26, rnd() * 11 - 2, -9 - rnd() * 3); st.setMatrixAt(i, M); } st.frustumCulled = false; s.scene.add(st);
    const D = 1.78, side = [-1.82, 1.82].map((x, w) => {
      const g = new THREE.Group(); g.position.x = x; s.scene.add(g); const top = w ? 0xbdbab2 : 0x8cb974, eg = w ? 0x8d8a83 : 0x9c7a55;
      const d = new THREE.Mesh(new THREE.CylinderGeometry(D, D * 0.9, 0.32, 64), [mat(eg), mat(top, { roughness: 1 }), mat(eg)]); d.position.y = -0.16; d.receiveShadow = true; g.add(d);
      if (w) for (let i = 0; i < 9; i++) { const a = i * 2.4 + 0.4, r = 0.55 + rnd() * 0.95, q = 0.09 + rnd() * 0.12, c = add(s, new THREE.TorusGeometry(q, 0.03, 8, 24), 0xcfccc4, [Math.cos(a) * r, 0.0, Math.sin(a) * r], g); c.rotation.x = Math.PI / 2; const f = add(s, new THREE.CircleGeometry(q, 24), 0x9b988f, [Math.cos(a) * r, 0.006, Math.sin(a) * r], g); f.rotation.x = -Math.PI / 2; f.castShadow = false; }
      else for (const [a, r, h] of [[2.6, 1.45, 0.8], [3.5, 1.4, 0.6], [0.35, 1.5, 0.65]]) { const q = tree({ h }); q.position.set(Math.cos(a) * r, 0, -Math.sin(a) * r); g.add(q); }
      // ばねのスタンド
      const A = new THREE.Group(); g.add(A); const met = mat(0xc3ccd3, { metalness: 0.5, roughness: 0.3 }); add(s, new THREE.BoxGeometry(1.1, 0.1, 0.7), 0x3f5563, [-0.15, 0.05, -0.1], A); add(s, new THREE.CylinderGeometry(0.045, 0.045, 3.25, 16), met, [-0.62, 1.68, -0.1], A); add(s, new THREE.BoxGeometry(0.98, 0.08, 0.1), met, [-0.18, 3.22, -0.05], A);
      const board = add(s, new THREE.BoxGeometry(0.5, 2.72, 0.04), 0xfdfcf6, [0.78, 1.76, -0.1], A); board.castShadow = false; for (let c = 0; c <= 16; c++) { const q = add(s, new THREE.BoxGeometry(c % 5 ? 0.12 : 0.24, 0.014, 0.01), c % 5 ? 0x7d8790 : 0x22262b, [0.65 + (c % 5 ? 0 : 0.06), 2.17 - c * 0.1, -0.075], A); q.castShadow = false; }
      const sp = spring(s, A), wt = new THREE.Group(); sp.position.set(0.12, 3.18, 0); A.add(wt); const hook = add(s, new THREE.CylinderGeometry(0.014, 0.014, 0.12, 8), met, [0, 0.05, 0], wt), ds = [0, 1, 2].map(i => add(s, new THREE.CylinderGeometry(0.24, 0.24, 0.125, 36), mat([0xd9843b, 0xc9722c, 0xb9631f][i], { metalness: 0.3, roughness: 0.4 }), [0, -0.075 - i * 0.135, 0], wt)); hook.castShadow = false;
      const nd = add(s, new THREE.BoxGeometry(0.62, 0.028, 0.02), new THREE.MeshBasicMaterial({ color: 0xe0332f }), [0.44, 2.17, 0.0], A), bar = add(s, new THREE.BoxGeometry(0.11, 1, 0.03), new THREE.MeshBasicMaterial({ color: 0xe0332f }), [0.95, 2, -0.06], A); nd.castShadow = bar.castShadow = false;
      // てんびん
      const B = new THREE.Group(); B.position.y = 0; g.add(B); const br = mat(0xd2a648, { metalness: 0.5, roughness: 0.3 }); add(s, new THREE.CylinderGeometry(0.5, 0.58, 0.12, 40), 0x3f5563, [0, 0.06, 0], B); add(s, new THREE.CylinderGeometry(0.05, 0.075, 1.95, 18), br, [0, 1.06, 0], B); const beam = new THREE.Group(); beam.position.y = 2.02; B.add(beam); add(s, new THREE.BoxGeometry(2.3, 0.075, 0.1), br, [0, 0, 0], beam); add(s, new THREE.SphereGeometry(0.1, 20, 14), br, [0, 0, 0], beam); const need = add(s, new THREE.BoxGeometry(0.03, 0.55, 0.02), new THREE.MeshBasicMaterial({ color: 0xe0332f }), [0, -0.3, 0.09], beam); need.castShadow = false; const sc = add(s, new THREE.BoxGeometry(0.44, 0.12, 0.02), 0xfdfcf6, [0, 1.42, 0.07], B); sc.castShadow = false; add(s, new THREE.BoxGeometry(0.02, 0.12, 0.012), 0x22262b, [0, 1.42, 0.085], B);
      const pan = [-1.08, 1.08].map((px, i) => { const p = new THREE.Group(); B.add(p); add(s, new THREE.CylinderGeometry(0.44, 0.3, 0.07, 40), mat(0xe3d3a3, { metalness: 0.45, roughness: 0.3 }), [0, -1.0, 0], p); for (const q of [0.3, 2.4, 4.5]) { const a = new THREE.Vector3(0, 0, 0), b = new THREE.Vector3(Math.cos(q) * 0.4, -0.97, Math.sin(q) * 0.4), c = add(s, new THREE.CylinderGeometry(0.01, 0.01, a.distanceTo(b), 6), br, [b.x / 2, b.y / 2, b.z / 2], p); c.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), a.sub(b).normalize()); } p.userData.x = px;
        p.userData.w = [0, 1, 2].map(j => i ? add(s, new THREE.CylinderGeometry(0.115, 0.125, 0.3, 26), mat(0xaeb7bd, { metalness: 0.6, roughness: 0.28 }), [[0, -0.16, 0.16][j], -0.81, [0.14, -0.1, -0.1][j]], p) : add(s, new THREE.CylinderGeometry(0.22, 0.22, 0.12, 36), mat([0xd9843b, 0xc9722c, 0xb9631f][j], { metalness: 0.3, roughness: 0.4 }), [0, -0.9 + j * 0.128, 0], p)); return p; });
      return { x, A, B, sp, wt, ds, nd, bar, beam, pan, y: 0, v: 0 };
    });
    const lb = side.map((o, w) => s.label(w ? '月' : '地球', [o.x, -0.1, 1.6], { acc: true, pri: 2 })), le = side.map(o => s.label('', [o.x + 0.85, 1, 0.1])), lz = side.map(o => s.label('', [o.x, 2.3, 0.1], { pri: 1 })), l0 = s.label('ばねがのびた分', [0, 0, 0], { pri: -1 }); l0.show = false; let mg = 300, sw = 1, a = 1;
    return (t, dt) => {
      const n = s.v.n, k = s.step, e = Math.min(1, dt * 5 + (dt ? 0 : 1)); a += ((k ? 0 : 1) - a) * e; if (n !== mg) { mg = n; sw = 1; } sw *= Math.exp(-dt * 1.1); if (k === 1 && s.st < 0.08) sw = 1;
      side.forEach((o, w) => {
        const G = w ? 1 / 6 : 1, tg = n / 100 * 0.5 * G, h = Math.min(dt, 0.05); for (let i = 0; i < 4; i++) { o.v += ((tg - o.y) * (w ? 12 : 26) - o.v * 2.6) * h / 4; o.y += o.v * h / 4; } if (!dt) o.y = tg; const L = 1.0 + Math.max(-0.1, o.y); o.sp.userData.set(L); o.wt.position.set(0.12, 3.18 - L - 0.1, 0); o.ds.forEach((d, i) => { d.visible = i < n / 100; }); o.nd.position.y = 3.17 - L; o.bar.scale.y = Math.max(0.002, L - 1); o.bar.position.y = 2.17 - (L - 1) / 2;
        o.A.visible = a > 0.5; o.B.visible = a <= 0.5; const q = Math.max(0.001, Math.abs(a - 0.5) * 2); o.A.scale.setScalar(a > 0.5 ? q : 0.001); o.B.scale.setScalar(a <= 0.5 ? q : 0.001);
        const r = 0.13 * sw * Math.sin(s.st * (w ? 1.6 : 3.4)); o.beam.rotation.z = r; o.pan.forEach(p => { p.position.set(p.userData.x * Math.cos(r), 2.0 + p.userData.x * Math.sin(r), 0); p.userData.w.forEach((d, i) => { d.visible = i < n / 100; }); });
        const cm = n / 20 * G, N = n / 100 * G; le[w].show = k === 0 && a > 0.9; le[w].set(w ? '約' + cm.toFixed(1) + ' cm' : cm.toFixed(1) + ' cm'); le[w].at(o.x + 1.42, w ? 2.17 - (L - 1) - 0.56 : 2.17 - (L - 1) / 2 - 0.12, 0.1); lz[w].set('つり合う（' + n + ' g）'); lz[w].show = k === 1 && Math.abs(r) < 0.05;
      });
    };
  },
});
