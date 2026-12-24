// 物のあたたまり方：解説の3D図解（①ビーカーの水の流れ ②金ぞくのぼうと試験管の水 ③だんぼうの部屋）
import { THREE, figure, ground, add, mat } from '../../assets/three/fig3d.js';
import { arrow } from '../../assets/three/anim3d.js';
import { person, rbox } from '../../assets/three/kit3d.js';
const R = Math.random, mix = (a, b, k) => a + (b - a) * k, cl = x => Math.max(0, Math.min(1, x)), glass = (o = 0.2) => mat(0xffffff, { transparent: true, opacity: o, roughness: 0.08, depthWrite: false, side: THREE.DoubleSide });
function flame(s, x, y, z, k = 1) { const g = new THREE.Group(); g.position.set(x, y, z); s.scene.add(g); for (const [r, c, h] of [[0.17, 0xf97316, 1.9], [0.1, 0xfde047, 1.5]]) { const m = new THREE.Mesh(new THREE.SphereGeometry(r * k, 16, 12), new THREE.MeshBasicMaterial({ color: c, toneMapped: false })); m.scale.y = h; m.position.y = r * k * h * 0.8; m.position.z = c === 0xfde047 ? 0.12 * k : 0; g.add(m); } s.onFrame(t => { g.scale.set(1 + 0.05 * Math.sin(t * 13), 1 + 0.1 * Math.sin(t * 9), 1); }); return g; }
function lamp(s, x, y, z, k = 1) { const a = add(s, new THREE.CylinderGeometry(0.3 * k, 0.42 * k, 0.42 * k, 28), mat(0xcfe2ea, { roughness: 0.2 }), [x, y + 0.21 * k, z]); add(s, new THREE.CylinderGeometry(0.12 * k, 0.14 * k, 0.16 * k, 18), 0x8a929a, [x, y + 0.5 * k, z]); return flame(s, x, y + 0.58 * k, z, k); }
// あたためられた水・空気が「上へ→横へ→ゆっくり下へ」と回る粒
function circ(s, { n, size, px, pz, pr, yb, yt, place }) {
  const m = new THREE.InstancedMesh(new THREE.SphereGeometry(size, 9, 7), mat(0xffffff, { roughness: 0.5 }), n), h = yt - yb, L = [], M = new THREE.Matrix4(), p = new THREE.Vector3(), c = new THREE.Color(); m.frustumCulled = false; s.scene.add(m);
  for (let i = 0; i < n; i++) { const q = R() * 0.34, b = yb + q * h * 0.8, t = yt - q * h, [ex, ez] = place(), a = R() * 6.28, X = px + Math.cos(a) * pr * R(), Z = pz + Math.sin(a) * pr * R(), V = (x, y, z) => new THREE.Vector3(x, y, z);
    L.push({ u: R(), v: 0.8 + R() * 0.4, c: new THREE.CatmullRomCurve3([V(mix(ex, X, 0.5), b, mix(ez, Z, 0.5)), V(X, b + 0.06 * h, Z), V(X, b + 0.45 * h, Z), V(X, t - 0.08 * h, Z), V(mix(X, ex, 0.5), t, mix(Z, ez, 0.5)), V(ex, t - 0.05 * h, ez), V(ex, mix(t, b, 0.3), ez), V(ex, mix(t, b, 0.6), ez), V(ex, b + 0.08 * h, ez)], true, 'centripetal') }); }
  for (let i = 0; i < n; i++) m.setColorAt(i, c.set(0xffffff));
  return (dt, speed, col) => { L.forEach((q, i) => { q.u = (q.u + dt * speed * q.v) % 1; q.c.getPoint(q.u, p); M.makeTranslation(p.x, p.y, p.z); m.setMatrixAt(i, M); const w = q.u * 9; col(c, p, w > 1 && w < 4.4); m.setColorAt(i, c); }); m.instanceMatrix.needsUpdate = m.instanceColor.needsUpdate = true; };
}

// ① ビーカーの水
figure('fig3d-1', {
  bg: 0xe6eef0, size: 6, fov: 30, swing: 0.12, phMin: 0, cam: { tgt: [0, 2.35, 0], dist: 11.2, th: 0.28, ph: 0.2 }, auto: 7,
  steps: [
    { b: '熱しはじめ', note: '底のはしを熱すると、そこの水だけがあたたまって、上へ動きはじめます。' },
    { b: '上にたまる', note: 'あたたかい水は上にとどまります。かわりに、つめたい水が下へおされて、熱い所へ回ってきます。' },
    { b: '全体へ', note: 'この動きがくり返されて、上の方からじゅんに、全体があたたまります。' },
  ],
  build(s) {
    ground(s, { r: 4.6, color: 0xd9c3a0, edge: 0xb99c74 });
    const y0 = 1.3, H = 2.75, r = 1.75, iron = mat(0x59636c, { metalness: 0.4, roughness: 0.5 });
    const ring = add(s, new THREE.TorusGeometry(1.95, 0.07, 12, 60), iron, [0, y0 - 0.12, 0]); ring.rotation.x = Math.PI / 2; for (let i = 0; i < 3; i++) { const a = i * 2.094 + 1.1; add(s, new THREE.CylinderGeometry(0.06, 0.06, y0 - 0.1, 12), iron, [Math.sin(a) * 1.95, (y0 - 0.1) / 2, Math.cos(a) * 1.95]); }
    add(s, new THREE.CylinderGeometry(1.95, 1.95, 0.03, 48), mat(0xaeb6bb, { transparent: true, opacity: 0.55 }), [0, y0 - 0.06, 0]);
    lamp(s, -1.1, 0, 0.3, 1.02);
    const g = add(s, new THREE.CylinderGeometry(r + 0.06, r + 0.06, 3.35, 56, 1, true), glass(0.22), [0, y0 + 1.67, 0]); g.castShadow = false; const rim = add(s, new THREE.TorusGeometry(r + 0.07, 0.045, 10, 64), mat(0xffffff, { roughness: 0.1 }), [0, y0 + 3.35, 0]); rim.rotation.x = Math.PI / 2;
    const w = c => { const m = add(s, new THREE.CylinderGeometry(r, r, 1, 56), mat(c, { transparent: true, opacity: 0.3, roughness: 0.15, depthWrite: false })); m.castShadow = false; return m; }, hot = w(0xec6fa6), cold = w(0x4f6bd8);
    const run = circ(s, { n: 330, size: 0.062, px: -1.12, pz: 0.3, pr: 0.3, yb: y0 + 0.12, yt: y0 + H - 0.1, place: () => { const a = R() * 6.28, q = Math.sqrt(R()) * 1.55; return [Math.cos(a) * q, Math.sin(a) * q]; } });
    const HOT = new THREE.Color(0xe8488f), COLD = new THREE.Color(0x3556d6), up = arrow(0xd6352b, 0.07), dn = arrow(0x2c4fc4, 0.07); s.scene.add(up, dn); up.set([-2.35, y0 + 0.4, 0.6], [-2.35, y0 + 2.4, 0.6]); dn.set([2.35, y0 + 2.4, 0.6], [2.35, y0 + 0.4, 0.6]);
    s.label('あたたまった水は上へ', [-2.2, y0 + 3.3, 0.6], { acc: true }); const l2 = s.label('つめたい水は下へ', [2.2, y0 + 3.3, 0.6]); s.label('ここを熱する', [-1.6, -0.35, 1.2]);
    let f = 0; const F = [0.06, 0.45, 1];
    return (t, dt) => {
      const goal = F[s.step]; f += (goal - f) * Math.min(1, dt * 0.9); const yy = y0 + H * (1 - f); hot.scale.y = Math.max(0.001, H * f); hot.position.y = yy + H * f / 2; cold.scale.y = Math.max(0.001, H * (1 - f)); cold.position.y = y0 + H * (1 - f) / 2; hot.visible = f > 0.01; cold.visible = f < 0.99;
      run(dt, 0.075, (c, p, plume) => c.lerpColors(COLD, HOT, plume ? cl((p.y - y0 - 0.1) * 2.4) : cl((p.y - yy) * 5 + 0.3)));
      const k = 0.75 + 0.25 * Math.sin(t * 3); up.grow(k); dn.grow(s.step ? k : 0); l2.show = s.step > 0;
    };
  },
});

// ② 金ぞくのぼうと試験管の水（真ん中を熱する）。ぼうはページと同じ式（銅・直径5mm・長さ12cm・12W・1マス2.5mm）で計算
const TC = [[0, 0x2563eb], [0.3, 0x06b6d4], [0.5, 0x84cc16], [0.7, 0xfacc15], [0.85, 0xf97316], [1, 0xdc2626]].map(([k, c]) => [k, new THREE.Color(c)]);
const tcol = (c, v) => { const f = cl((v - 20) / 80); let k = 1; while (k < TC.length - 1 && f > TC[k][0]) k++; return c.lerpColors(TC[k - 1][1], TC[k][1], cl((f - TC[k - 1][0]) / (TC[k][0] - TC[k - 1][0]))); };
const ROD = (() => { const N = 48, dx = 2.5e-3, h = 0.02, a = 1.11e-4 * h / dx / dx, out = []; let T = new Float32Array(N).fill(20); for (let i = 0; i <= 45 / h; i++) { if (i % 50 === 0) out.push(T.slice()); const Q = new Float32Array(N); for (let j = 0; j < N; j++) Q[j] = T[j] + a * ((T[j - 1] ?? T[j]) + (T[j + 1] ?? T[j]) - 2 * T[j]) - 0.004 * h * (T[j] - 20) + (j >= 22 && j <= 25 ? 12 / (4 * 3.45e6 * 4.9e-8) * h : 0); T = Q; } return out; })();
const rodT = (t, u) => { const i = Math.min(44, Math.floor(t)), k = Math.min(1, t - i), j = Math.min(47, Math.floor(u * 48)); return mix(ROD[i][j], ROD[i + 1][j], k); };
const tubeT = (t, u) => { const e = cl((u - 0.47) * 14); return 20 + e * t * (0.92 + 0.16 * u); };      // 真ん中を熱した試験管：熱した所より上だけ（ページの表・図2に合わせた目安）
figure('fig3d-2', {
  bg: 0xeef1ea, size: 6, fov: 30, swing: 0.1, phMin: -0.05, cam: { tgt: [0, 2.35, 0], dist: 11.6, th: 0.1, ph: 0.16 }, auto: 6,
  steps: [
    { b: '5秒後', note: 'どちらも、真ん中を熱しはじめた所です。' },
    { b: '20秒後', note: '金ぞくのぼうは、上へも下へも同じように熱が伝わります。水は、熱した所より上だけがあたたまります。' },
    { b: '40秒後', note: 'ぼうは両はしまであたたまりました。試験管の下の水は、まだつめたいままです。' },
  ],
  build(s) {
    ground(s, { r: 5, color: 0xd9c3a0, edge: 0xb99c74 }); const iron = mat(0x6b757e, { metalness: 0.4, roughness: 0.45 });
    const stand = (x, y) => { add(s, rbox(1.5, 0.14, 1, 0.05), iron, [x, 0.07, -1.1]); add(s, new THREE.CylinderGeometry(0.06, 0.06, 4.4, 14), iron, [x, 2.2, -1.2]); const c = add(s, new THREE.CylinderGeometry(0.05, 0.05, 1.1, 12), iron, [x, y, -0.65]); c.rotation.x = Math.PI / 2; };
    stand(-2.35, 2.5); stand(2.1, 3.7);
    const vc = (geo, o = {}) => { geo.setAttribute('color', new THREE.BufferAttribute(new Float32Array(geo.attributes.position.count * 3), 3)); return mat(0xffffff, { vertexColors: true, roughness: 0.4, ...o }); };
    const RL = 4.2, rg = new THREE.CylinderGeometry(0.17, 0.17, RL, 22, 60), rod = add(s, rg, vc(rg, { metalness: 0.15 }), [-2.35, 2.5, 0]); rod.rotation.z = -Math.PI / 3;
    const WH = 2.9, wg = new THREE.CylinderGeometry(0.42, 0.42, WH, 30, 60), wat = add(s, wg, vc(wg), [2.1, 2.35, 0]), wb = add(s, new THREE.SphereGeometry(0.42, 30, 16, 0, 6.3, Math.PI / 2, Math.PI / 2), 0x2563eb, [2.1, 0.9, 0]);
    add(s, new THREE.CylinderGeometry(0.52, 0.52, 3.7, 36, 1, true), glass(0.3), [2.1, 2.75, 0]).castShadow = false; add(s, new THREE.SphereGeometry(0.52, 32, 16, 0, 6.3, Math.PI / 2, Math.PI / 2), glass(0.3), [2.1, 0.9, 0]).castShadow = false; const rim = add(s, new THREE.TorusGeometry(0.55, 0.05, 10, 40), mat(0xffffff, { roughness: 0.1 }), [2.1, 4.6, 0]); rim.rotation.x = Math.PI / 2;
    lamp(s, -2.35, 1.0, 0.05, 1.05); add(s, rbox(1.3, 0.98, 1.1, 0.06), 0x9aa7ad, [-2.35, 0.5, 0.15]); const f2 = flame(s, 1.42, 2.1, 0.1, 1.15); f2.rotation.z = -0.5; add(s, rbox(0.9, 1.3, 0.9, 0.06), 0x9aa7ad, [1.1, 0.66, 0.15]); add(s, new THREE.CylinderGeometry(0.32, 0.42, 0.5, 28), mat(0xcfe2ea, { roughness: 0.2 }), [1.22, 1.58, 0.1]); add(s, new THREE.CylinderGeometry(0.1, 0.12, 0.2, 18), 0x8a929a, [1.3, 1.95, 0.1]);
    const A = [arrow(0xd6352b, 0.07), arrow(0xd6352b, 0.07), arrow(0xd6352b, 0.07)]; s.scene.add(...A); const c6 = Math.cos(Math.PI / 6), s6 = 0.5, P = (k, d) => [-2.35 + c6 * k - s6 * d, 2.5 + s6 * k + c6 * d, 0.1]; A[0].set(P(0.45, 0.5), P(1.75, 0.5)); A[1].set(P(-0.45, 0.5), P(-1.75, 0.5)); A[2].set([3.0, 2.5, 0.1], [3.0, 3.7, 0.1]);
    s.label('金ぞくのぼう', [-2.9, 4.45, 0], { acc: true }); s.label('試験管の水', [2.1, 4.95, 0], { acc: true }); const lc = s.label('下はつめたい', [3.3, 1.15, 0.2]), lh = s.label('上だけ', [3.4, 3.75, 0]);
    const c = new THREE.Color(), paint = (geo, h, fn) => { const p = geo.attributes.position, k = geo.attributes.color; for (let i = 0; i < p.count; i++) { tcol(c, fn(p.getY(i) / h + 0.5)); k.setXYZ(i, c.r, c.g, c.b); } k.needsUpdate = true; };
    let T = 0; const TT = [5, 20, 40]; s.onStep = i => { if (!i) T = 0; };
    return (t, dt) => { const g = TT[s.step]; T += Math.sign(g - T) * Math.min(Math.abs(g - T), dt * 13); paint(rg, RL, u => rodT(T, u)); paint(wg, WH, u => tubeT(T, u)); const k = 0.75 + 0.25 * Math.sin(t * 3); A.forEach(a => a.grow(s.step ? k : 0)); lc.show = lh.show = s.step > 0; };
  },
});

// ③ だんぼうの部屋
figure('fig3d-3', {
  bg: 0xdfe7ee, size: 7, fov: 30, swing: 0.1, phMin: 0, cam: { tgt: [0.1, 1.62, 0], dist: 11.2, th: 0.36, ph: 0.24 }, auto: 7,
  steps: [
    { b: 'つけた直後', note: 'ストーブであたためられた空気は、まず上へ動きます。' },
    { b: '天井にたまる', note: 'あたたかい空気は天井の近くにたまり、足もとはつめたいままです。' },
    { b: '空気を回す', note: 'せんぷうきで空気を回すと、天井と足もとの差が小さくなります。' },
  ],
  build(s) {
    const W = 6.4, D = 3.6, H = 3.5; add(s, new THREE.BoxGeometry(W, 0.2, D), 0xc99c68, [0, -0.1, 0]); add(s, new THREE.BoxGeometry(W, H, 0.12), 0xf4eee2, [0, H / 2, -D / 2]); add(s, new THREE.BoxGeometry(0.12, H, D), 0xe9e1d2, [-W / 2, H / 2, 0]);
    add(s, new THREE.BoxGeometry(1.5, 1.25, 0.06), mat(0xa9cfe6, { roughness: 0.2 }), [1.5, 1.95, -D / 2 + 0.07]); for (const [w, h, x, y] of [[1.66, 0.09, 1.5, 2.6], [1.66, 0.09, 1.5, 1.3], [0.07, 1.3, 1.5, 1.95], [0.09, 1.36, 0.7, 1.95], [0.09, 1.36, 2.3, 1.95]]) add(s, new THREE.BoxGeometry(w, h, 0.1), 0xffffff, [x, y, -D / 2 + 0.1]);
    add(s, rbox(1.15, 0.95, 0.6, 0.08), 0x47525c, [-2.35, 0.5, -0.7]); for (let i = 0; i < 4; i++) add(s, new THREE.BoxGeometry(0.9, 0.08, 0.04), new THREE.MeshBasicMaterial({ color: 0xff7a3c, toneMapped: false }), [-2.35, 0.26 + i * 0.17, -0.38]);
    const man = person({ h: 1.75, shirt: 0x2f8f9d }); man.position.set(0.5, 0, 0.3); s.scene.add(man);
    const fan = new THREE.Group(); fan.position.set(2.45, 0, 0.5); s.scene.add(fan); add(s, new THREE.CylinderGeometry(0.34, 0.38, 0.09, 30), 0x5c6b78, [0, 0.05, 0], fan); add(s, new THREE.CylinderGeometry(0.05, 0.05, 0.75, 14), 0x5c6b78, [0, 0.42, 0], fan); const hd = new THREE.Group(); hd.position.y = 0.95; hd.rotation.set(-0.7, -0.9, 0, 'YXZ'); fan.add(hd); add(s, new THREE.TorusGeometry(0.42, 0.03, 10, 40), 0x5c6b78, [0, 0, 0], hd); const bl = new THREE.Group(); hd.add(bl); for (let i = 0; i < 4; i++) { const b = add(s, new THREE.SphereGeometry(0.19, 14, 10), 0x2f7fb0, [Math.cos(i * 1.571) * 0.2, Math.sin(i * 1.571) * 0.2, 0], bl); b.scale.set(1, 1, 0.16); }
    const run = circ(s, { n: 300, size: 0.052, px: -2.35, pz: -0.65, pr: 0.42, yb: 0.35, yt: H - 0.15, place: () => [mix(-1.6, W / 2 - 0.25, R()), mix(-D / 2 + 0.25, D / 2 - 0.2, R())] });
    const HOT = new THREE.Color(0xe8552b), COLD = new THREE.Color(0x3f86d8), MID = new THREE.Color(0xf0a63c), LAY = new THREE.Color();
    const up = s.label('天井近くは あたたかい', [0.9, H + 0.1, 0.6], { acc: true }), lo = s.label('足もとは つめたい', [2.1, 0.05, 1.5]), ev = s.label('上も下も 同じくらい', [0.6, H + 0.1, 0.6], { acc: true });
    let f = 0, m = 0; return (t, dt) => {
      const q = s.step; f += ((q ? 0.62 : 0.08) - f) * Math.min(1, dt * 1.1); m += ((q === 2 ? 1 : 0) - m) * Math.min(1, dt * 0.9); bl.rotation.z += dt * 14 * m; fan.visible = q === 2; up.show = lo.show = q === 1; ev.show = q === 2 && s.st > 1;
      const yy = H * (1 - f); run(dt, 0.06 + 0.07 * m, (c, p, plume) => { const k = plume ? cl((p.y - 0.5) * 3) : cl((p.y - yy) * 1.1 + 0.35); LAY.lerpColors(COLD, HOT, k); c.copy(LAY).lerp(MID, m * (plume ? 0.35 : 0.92)); });
    };
  },
});
