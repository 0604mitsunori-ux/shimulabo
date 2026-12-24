// ブラックホールと光：解説の3D図解（①光の3つの運命 ②真後ろの光が輪に見えるわけ）。光の道は一般相対性理論（シュヴァルツシルト時空）の式 u''=1.5u²−u で計算。長さの単位は Rs
import { THREE, figure, flow } from '../../assets/three/fig3d.js';
import { earth } from '../../assets/three/kit3d.js';
const V = (x, y, z) => new THREE.Vector3(x, y, z), BM = (color, opacity = 1, o = {}) => new THREE.MeshBasicMaterial({ color, transparent: opacity < 1, opacity, depthWrite: opacity === 1, toneMapped: false, ...o });
const F = u => 1.5 * u * u - u, step = (u, w, h) => { const a = w, b = F(u), c = w + h / 2 * b, d = F(u + h / 2 * a), e = w + h / 2 * d, f = F(u + h / 2 * c), g = w + h * f, i = F(u + h * e); return [u + h / 6 * (a + 2 * c + 2 * e + g), w + h / 6 * (b + 2 * d + 2 * f + i)]; };
// ねらう位置 b の光の道（左の遠くから右向きに来る）→ 平面の点の列
function ray(b, X = 9, R = 9.6) {
  const r0 = Math.hypot(X, b); let u = 1 / r0, w = Math.sqrt(Math.max(0, 1 / (b * b) - u * u + u * u * u)), f = Math.asin(b / r0); const P = [V(-r0 * Math.cos(f), r0 * Math.sin(f), 0)];
  for (let i = 0; i < 6000; i++) { [u, w] = step(u, w, 0.006); f += 0.006; const r = 1 / u; if (u >= 1 / 0.98 || u <= 0) break; P.push(V(-r * Math.cos(f), r * Math.sin(f), 0)); if (r > R && w < 0) break; }
  return P;
}
// 点の列を同じ間かくに並べ直した曲線（光が一定の速さで進んで見える）
class Poly extends THREE.Curve { constructor(P) { super(); this.isCurve = true; this.P = P; this.L = [0]; for (let i = 1; i < P.length; i++) this.L.push(this.L[i - 1] + P[i].distanceTo(P[i - 1])); this.len = this.L[P.length - 1]; } getPoint(u, v = V()) { const { P, L } = this, t = Math.min(1, Math.max(0, u)) * this.len; let a = 0, b = L.length - 1; while (b - a > 1) { const m = (a + b) >> 1; if (L[m] <= t) a = m; else b = m; } return v.copy(P[a]).lerp(P[b], (t - L[a]) / Math.max(1e-9, L[b] - L[a])); } getPointAt(u, v) { return this.getPoint(u, v); } getTangentAt(u, v) { return this.getTangent(u, v); } }
let GT; const glowTex = () => { if (GT) return GT; const c = document.createElement('canvas'); c.width = c.height = 128; const g = c.getContext('2d'), q = g.createRadialGradient(64, 64, 4, 64, 64, 64); q.addColorStop(0, 'rgba(255,255,255,.95)'); q.addColorStop(0.4, 'rgba(255,255,255,.3)'); q.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = q; g.fillRect(0, 0, 128, 128); return GT = new THREE.CanvasTexture(c); };
const glow = (color, size, o = 1) => { const p = new THREE.Sprite(new THREE.SpriteMaterial({ map: glowTex(), color, transparent: true, opacity: o, depthWrite: false, blending: THREE.AdditiveBlending })); p.scale.setScalar(size); return p; };
function stars(s) { const n = 380, a = new Float32Array(n * 3); for (let i = 0; i < n; i++) { const u = Math.random() * 2 - 1, f = Math.random() * 6.283, q = Math.sqrt(1 - u * u), R = 60 + Math.random() * 20; a.set([R * q * Math.cos(f), R * u, R * q * Math.sin(f)], i * 3); } const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(a, 3)); s.scene.add(new THREE.Points(g, new THREE.PointsMaterial({ color: 0xb9c8f0, size: 1.8, sizeAttenuation: false, transparent: true, opacity: 0.7 }))); }
// 黒い球＝事象の地平線（半径1）、うすい球と輪＝光子球（半径1.5）
function hole(s) { const g = new THREE.Group(); s.scene.add(g); const h = glow(0x6f8cff, 6.4, 0.55); g.add(h); const b = new THREE.Mesh(new THREE.SphereGeometry(1, 56, 40), new THREE.MeshBasicMaterial({ color: 0x000000 })), q = new THREE.Mesh(new THREE.SphereGeometry(1.5, 48, 32), BM(0xffb35c, 0.2, { side: THREE.BackSide })), r = new THREE.Mesh(new THREE.TorusGeometry(1.5, 0.018, 8, 90), BM(0xffb35c, 0.9)), e = new THREE.Mesh(new THREE.TorusGeometry(1.005, 0.02, 8, 80), BM(0x8fa8ff, 0.9)); b.renderOrder = 1; q.renderOrder = 2; g.add(b, q, r, e); return { g, r, e, q }; }
const BASE = { bg: 0x0a1024, fov: 32, shadows: false, phMin: -0.4 };

figure('fig3d-1', {
  ...BASE, cam: { tgt: [0, 0.2, 0], dist: 14.5, th: -0.35, ph: 0.22 }, auto: 7, swing: 0.2,
  steps: [
    { b: '遠くを通る', note: '進む向きを少しだけ曲げられて、そのまま飛び去ります。', cam: { tgt: [0, 1.7, 0], dist: 14.5, th: -0.35, ph: 0.2 } },
    { b: 'ぎりぎり', note: '光子球のすぐそばでは、ブラックホールのまわりをぐるりと回りこんでから出ていきます。', cam: { tgt: [0.2, 0.2, 0], dist: 9.4, th: -0.3, ph: 0.25 } },
    { b: '近すぎる', note: '事象の地平線をこえた光は、二度と外へ出られません。だから黒く見えます。', cam: { tgt: [-0.4, 0.2, 0], dist: 9.4, th: -0.42, ph: 0.25 } },
  ],
  build(s) {
    stars(s); const H = hole(s), C = [0xffe27a, 0xff9d5c, 0xff6b7d], rays = [5.2, 2.6035, 2.0].map((b, i) => { const c = new Poly(ray(b)), m = new THREE.Mesh(new THREE.TubeGeometry(c, i === 1 ? 420 : 220, 0.035, 8), BM(C[i], 0.9)); s.scene.add(m); const f = flow(s, c, { n: 16, color: 0xffffff, size: 0.085, speed: 0.12 * 20 / c.len, glow: true }); return { c, m, f }; });
    const L0 = s.label('事象の地平線', [0, -1.0, 0.2], { dk: true }), L1 = s.label('光子球', [1.35, 1.0, 0], { dk: true }), Lin = s.label('光', [-5.5, 0, 0], { pri: 2 }), Lout = s.label('', [0, 0, 0], { acc: true });
    const T = ['少し曲がって飛び去る', '回りこんでから出ていく', '落ちて、出られない'], at = [[5.2, 4.3], [2.9, -2.4], [-2.6, 2.6]];
    s.onStep = i => { Lout.set(T[i]); Lout.at(...at[i], 0); };
    return () => { const i = s.step; rays.forEach((q, j) => { q.f.on = j === i; const o = j === i ? 0.95 : 0.2; q.m.material.opacity += (o - q.m.material.opacity) * 0.12; }); const y = [5.2, 2.6, 2.0][i]; Lin.at(i ? -3.6 : -5.6, y + 0.12, 0); H.r.lookAt(s.camera.position); H.e.lookAt(s.camera.position); };
  },
});

figure('fig3d-2', {
  ...BASE, cam: { tgt: [0, 0.2, 0.4], dist: 21, th: 1.3, ph: 0.3 }, auto: 7, swing: 0.1,
  steps: [
    { b: '上と下の光', note: '真後ろの銀河から出た光は、ブラックホールの上と下で曲げられて、どちらも地球にとどきます。', cam: { tgt: [0, 0.2, 0.4], dist: 18.6, th: 1.42, ph: 0.16 } },
    { b: 'まわり全部', note: '右も左もななめも同じです。まわり全部の光が、同じように曲げられて地球に集まります。', cam: { tgt: [0, 0.1, 1.0], dist: 18.6, th: 1.12, ph: 0.34 } },
    { b: '地球から見る', note: 'だから地球からは、1つの銀河が光の輪に見えます。これがアインシュタインリングです。', cam: { tgt: [0, 0, 0], dist: 15.8, th: 0, ph: 0 } },
  ],
  build(s) {
    stars(s); const H = hole(s), D = 7.6;
    // 左右対称の道：いちばん近い点 r0 から出て、半回転の半分（90°）で距離 D に届く r0 をさがす
    const half = r0 => { let u = 1 / r0, w = 0, f = 0; const P = [[r0, 0]]; while (u > 1 / D && f < 6) { [u, w] = step(u, w, 0.004); f += 0.004; P.push([1 / u, f]); } return { P, f }; };
    let a = 1.6, b = 6; for (let i = 0; i < 40; i++) { const m = (a + b) / 2; if (half(m).f > Math.PI / 2) a = m; else b = m; } const { P } = half((a + b) / 2);
    const line = []; for (let i = P.length - 1; i > 0; i -= 3) line.push([-P[i][0] * Math.sin(P[i][1]), P[i][0] * Math.cos(P[i][1])]); for (let i = 0; i < P.length; i += 3) line.push([P[i][0] * Math.sin(P[i][1]), P[i][0] * Math.cos(P[i][1])]);   // [z, 軸からのきょり]
    const e = line[line.length - 1], e2 = line[line.length - 6], ringR = Math.abs((e2[1] - e[1]) / (e2[0] - e[0])) * D;   // 届いた光をまっすぐ延ばした所＝見かけの位置
    const N = 20, rays = [], beads = [];
    for (let i = 0; i < N; i++) { const q = i / N * Math.PI * 2 + Math.PI / 2, c = new Poly(line.map(([z, r]) => V(r * Math.cos(q), r * Math.sin(q), z))), m = new THREE.Mesh(new THREE.TubeGeometry(c, 90, 0.03, 6), BM(0xffd166, 0.9)); s.scene.add(m); const main = i === 0 || i === N / 2; rays.push({ m, main }); beads.push({ main, f: flow(s, c, { n: 9, color: 0xffffff, size: 0.075, speed: 0.13, glow: true }) }); }
    const gal = new THREE.Group(); gal.position.z = -D; gal.add(glow(0xffd98a, 2.2)); for (let i = 0; i < 90; i++) { const q = i * 0.35, r = 0.1 + i * 0.0085, d = new THREE.Mesh(new THREE.SphereGeometry(0.035, 6, 5), BM(i % 3 ? 0xffe9b8 : 0xffb35c)); d.position.set(Math.cos(q + (i % 2) * Math.PI) * r, Math.sin(q + (i % 2) * Math.PI) * r * 0.55, Math.sin(q) * 0.1); gal.add(d); } s.scene.add(gal);
    const ea = earth({ r: 0.62 }); ea.position.z = D + 0.35; s.scene.add(ea);
    const ring = new THREE.Mesh(new THREE.TorusGeometry(ringR, 0.09, 14, 120), BM(0xffe2a0, 1)), halo = new THREE.Mesh(new THREE.TorusGeometry(ringR, 0.3, 14, 120), BM(0xffb35c, 0.22, { blending: THREE.AdditiveBlending })); s.scene.add(ring, halo);
    const Lg = s.label('真後ろの銀河', [0, 1.0, -D]), Le = s.label('地球', [0, 0.85, D + 0.35]), Lb = s.label('ブラックホール', [0, -2.25, 0], { dk: true }), Lr = s.label('光の輪に見える', [0, ringR - 1.05, 0], { acc: true }); let k = 0;
    return (t, dt) => {
      const i = s.step; k += ((i === 2 ? 1 : 0) - k) * Math.min(1, dt * 2.6);
      rays.forEach(q => { q.m.visible = (i > 0 || q.main) && k < 0.9; q.m.material.opacity = (q.main ? 0.95 : 0.5) * (1 - k); }); beads.forEach(q => { q.f.on = i < 2 && (i > 0 || q.main); });
      ring.visible = halo.visible = k > 0.05; ring.material.transparent = true; ring.material.opacity = k; halo.material.opacity = 0.24 * k * (1 + 0.15 * Math.sin(t * 2));
      gal.visible = Lg.show = i < 2; ea.visible = Le.show = i < 2; ea.rotation.y = t * 0.3; gal.rotation.z = t * 0.1; Lr.show = i === 2; H.r.lookAt(s.camera.position); H.e.lookAt(s.camera.position);
    };
  },
});
