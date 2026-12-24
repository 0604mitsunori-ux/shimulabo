// 三体問題：解説の3D図解（①2つなら同じ道・3つだと決まらない ②ほんの少しのずれが大きくなる）。どちらも万有引力だけで計算した立体の道
import { THREE, figure } from '../../assets/three/fig3d.js';
const COL = [0x5dd6ff, 0xff7a9c, 0xffd166], REC = 0.02;
// 万有引力（G=1）で動かして、REC ごとの位置を記録する（速度ベルレ法・きざみ 0.0005）
function run(P, V, m, T, h = 0.0005) {
  const n = P.length, p = P.map(x => [...x]), v = V.map(x => [...x]), a = P.map(() => [0, 0, 0]), out = [p.map(x => [...x])], E = Math.round(REC / h);
  const acc = () => { for (const q of a) q[0] = q[1] = q[2] = 0; for (let i = 0; i < n; i++) for (let j = i + 1; j < n; j++) { const x = p[j][0] - p[i][0], y = p[j][1] - p[i][1], z = p[j][2] - p[i][2], r2 = x * x + y * y + z * z, q = 1 / (r2 * Math.sqrt(r2)); a[i][0] += m[j] * x * q; a[i][1] += m[j] * y * q; a[i][2] += m[j] * z * q; a[j][0] -= m[i] * x * q; a[j][1] -= m[i] * y * q; a[j][2] -= m[i] * z * q; } };
  acc();
  for (let s = 1, N = Math.round(T / h); s <= N; s++) { for (let i = 0; i < n; i++) for (let k = 0; k < 3; k++) { v[i][k] += a[i][k] * h / 2; p[i][k] += v[i][k] * h; } acc(); for (let i = 0; i < n; i++) for (let k = 0; k < 3; k++) v[i][k] += a[i][k] * h / 2; if (s % E === 0) out.push(p.map(x => [...x])); }
  return out;
}
const P3 = [[0.738, -0.522, 1.033], [-0.847, 0.773, -0.829], [0.109, -0.251, -0.204]], V3 = [[0.186, -0.243, -0.427], [0.3, 0.474, 0.315], [-0.486, -0.231, 0.113]], M3 = [1, 1, 1], T3 = 16;
const at = (o, t) => { const u = Math.min(o.length - 1.001, Math.max(0, t / REC)), i = Math.floor(u), k = u - i; return o[i].map((p, j) => p.map((x, c) => x + (o[i + 1][j][c] - x) * k)); };
class Path extends THREE.Curve { constructor(o, j) { super(); this.o = o; this.j = j; } getPoint(u, v = new THREE.Vector3()) { return v.set(...at(this.o, u * (this.o.length - 1) * REC)[this.j]); } getPointAt(u, v) { return this.getPoint(u, v); } getTangentAt(u, v) { return this.getTangent(u, v); } }
// 通った道（t0〜t1 の間だけ見せる）
function track(s, o, j, color, r = 0.02, opacity = 0.85) { const n = 900, ring = 6, m = new THREE.Mesh(new THREE.TubeGeometry(new Path(o, j), n, r, ring), new THREE.MeshBasicMaterial({ color, transparent: true, opacity, toneMapped: false })); m.frustumCulled = false; s.scene.add(m); const T = (o.length - 1) * REC; m.show = (a, b) => { const i = Math.max(0, Math.floor(a / T * n)), k = Math.min(n, Math.ceil(b / T * n)); m.geometry.setDrawRange(i * ring * 6, Math.max(0, k - i) * ring * 6); m.visible = k > i; }; return m; }
let glowT; function glowTex() { if (glowT) return glowT; const c = document.createElement('canvas'); c.width = c.height = 128; const g = c.getContext('2d'), q = g.createRadialGradient(64, 64, 6, 64, 64, 64); q.addColorStop(0, 'rgba(255,255,255,.9)'); q.addColorStop(0.35, 'rgba(255,255,255,.28)'); q.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = q; g.fillRect(0, 0, 128, 128); return glowT = new THREE.CanvasTexture(c); }
function star(s, color, r) { const g = new THREE.Group(), a = new THREE.Mesh(new THREE.SphereGeometry(r, 28, 20), new THREE.MeshBasicMaterial({ color, toneMapped: false })), b = new THREE.Sprite(new THREE.SpriteMaterial({ map: glowTex(), color, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending })); b.scale.setScalar(r * 6.5); g.add(a, b); s.scene.add(g); return g; }
function space(s, y = -1.75) {
  const n = 420, a = new Float32Array(n * 3); for (let i = 0; i < n; i++) { const u = Math.random() * 2 - 1, f = Math.random() * 6.283, q = Math.sqrt(1 - u * u), R = 34 + Math.random() * 20; a.set([R * q * Math.cos(f), R * u, R * q * Math.sin(f)], i * 3); }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(a, 3)); s.scene.add(new THREE.Points(g, new THREE.PointsMaterial({ color: 0xc9d8ff, size: 1.9, sizeAttenuation: false, transparent: true, opacity: 0.75 })));
  const d = new THREE.PolarGridHelper(3.3, 12, 5, 72, 0x3d5688, 0x2a3c66); d.position.y = y; d.material.transparent = true; d.material.opacity = 0.75; s.scene.add(d);
}
const BASE = { bg: 0x080d1e, fov: 30, shadows: false, phMin: 0, swing: 0.22 };

figure('fig3d-1', {
  ...BASE, cam: { tgt: [0, -0.1, 0], dist: 8.4, th: 0.5, ph: 0.42 }, auto: 11,
  steps: [
    { b: '天体が2つ', note: '2つだけなら、それぞれが同じ楕円（だえん）の道を何度でもくり返します。だから、先の位置もわかります。', cam: { tgt: [0, -0.15, 0], dist: 6.3, th: 0.5, ph: 0.55 } },
    { b: '天体が3つ', note: '1つふえただけで、道がからみ合います。ふつうは同じ道をくり返さず、先の位置を表すきれいな式もありません。', cam: { tgt: [0, 0, 0], dist: 7.4, th: 0.5, ph: 0.4 }, sec: 14 },
  ],
  build(s) {
    space(s);
    // 二体：重さ 1 と 0.7、相対の軌道は半長径 2・つぶれ 0.45（ケプラーの法則と同じ動きになる）
    const m = [1, 0.7], M = 1.7, a = 2, e = 0.45, rp = a * (1 - e), vp = Math.sqrt(M * (1 + e) / (a * (1 - e))), I = 0.42, px = [Math.cos(I), Math.sin(I), 0], c = 0.5 * a * e;
    const two = run([[px[0] * rp * 0.7 / M, px[1] * rp * 0.7 / M, 0], [-px[0] * rp / M, -px[1] * rp / M, 0]], [[0, 0, vp * 0.7 / M], [0, 0, -vp / M]], m, T3);
    const three = run(P3, V3, M3, T3);
    const g2 = [0, 1].map(j => ({ b: star(s, COL[j], j ? 0.12 : 0.15), k: track(s, two, j, COL[j], 0.022) })), g3 = [0, 1, 2].map(j => ({ b: star(s, COL[j], 0.14), k: track(s, three, j, COL[j], 0.018, 0.8) }));
    const L1 = s.label('同じ道をくり返す', [0, 1.1, 0], { acc: true }), L2 = s.label('同じ道をくり返さない', [0, 1.6, 0], { acc: true });
    let t0 = 0; s.onStep = i => { t0 = i ? 4 : 3; };
    return () => {
      const i = s.step, t = i ? (t0 + s.st * 1.15) : t0 + s.st * 1.5, P2 = (2 * Math.PI) * Math.sqrt(a ** 3 / M);
      const T = i ? 4 + (t - 4) % (T3 - 4) : t % P2;
      g2.forEach((q, j) => { q.b.visible = q.k.visible = !i; if (!i) { q.b.position.set(...at(two, T)[j]); q.k.show(0, Math.min(P2, t)); } });
      g3.forEach((q, j) => { q.b.visible = q.k.visible = !!i; if (i) { q.b.position.set(...at(three, T)[j]); q.k.show(0, T); } });
      L1.show = !i && t > P2 * 0.9; L2.show = !!i;
    };
  },
});

figure('fig3d-2', {
  ...BASE, cam: { tgt: [0, -0.05, 0], dist: 7.2, th: 0.35, ph: 0.4 }, auto: 8,
  steps: [
    { b: 'はじめ', note: '同じ星を、出発の位置だけ約1000分の1ずらして2回動かします。はじめは、ぴったり重なって見えます。' },
    { b: 'しばらく後', note: 'まだ同じ道に見えますが、2つのずれは少しずつ大きくなっています。' },
    { b: 'もっと後', note: 'とつぜん別々の道へ。同じ法則で動いているのに、まったくちがう場所にいます。' },
  ],
  build(s) {
    space(s); const p2 = P3.map(x => [...x]); p2[0][0] += 0.002;
    const A = run(P3, V3, M3, T3), B = run(p2, V3, M3, T3), CA = 0xffa63d, CB = 0x4fd8ff;
    const mk = (o, c, r) => ({ o, b: [0, 1, 2].map(j => { const q = star(s, j ? 0x7382a8 : c, j ? 0.09 : r); return q; }), k: track(s, o, 0, c, r === 0.15 ? 0.022 : 0.034, r === 0.15 ? 1 : 0.55) });
    const a = mk(A, CA, 0.15), b = mk(B, CB, 0.17); b.b[0].children[0].material.transparent = true; b.b[0].children[0].material.opacity = 0.6;
    const la = s.label('1回目', [0, 0.28, 0], { obj: a.b[0], acc: true }), lb = s.label('2回目（少しずらした）', [0, -0.5, 0], { obj: b.b[0] }), ln = s.label('', [0, 1.62, 0], { dk: true, pri: 3 });
    const seg = [[0, 6], [6, 11], [11, 15.6]], bar = new THREE.Mesh(new THREE.CylinderGeometry(0.018, 0.018, 1, 8), new THREE.MeshBasicMaterial({ color: 0xffffff, transparent: true, opacity: 0.75 })); s.scene.add(bar);
    const u = new THREE.Vector3(), v = new THREE.Vector3(), up = new THREE.Vector3(0, 1, 0);
    return () => {
      const [q0, q1] = seg[s.step], T = Math.min(q1, q0 + s.st * 1.25);
      for (const w of [a, b]) { const P = at(w.o, T); w.b.forEach((g, j) => g.position.set(...P[j])); w.k.show(Math.max(0, T - 5.5), T); }
      u.copy(a.b[0].position); v.copy(b.b[0].position); const uy = u.y, vy = v.y, d = u.distanceTo(v); bar.visible = d > 0.35; bar.position.copy(u).add(v).multiplyScalar(0.5); bar.scale.y = d; if (d > 1e-6) bar.quaternion.setFromUnitVectors(up, v.sub(u).normalize());
      const k = d / 0.002; ln.set('2つのずれ：はじめの' + (k < 1.5 ? '1倍' : k < 100 ? '約' + Math.round(k) + '倍' : '約' + Math.round(k / 10) * 10 + '倍')); la.show = d > 0.2; lb.p.y = d > 0.2 ? (vy > uy ? 0.28 : -0.62) : 0.3; la.p.y = d > 0.2 && vy > uy ? -0.62 : 0.28;
      lb.set(d > 0.2 ? '2回目' : '1回目と2回目が重なっている');
    };
  },
});
