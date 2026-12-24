// ダブルスリット実験：解説の3D図解（①2つの波の重なり ②粒が1つずつたまって縞になる）。どちらも同じすき間・同じ波長で計算
import { THREE, figure, add, mat } from '../../assets/three/fig3d.js';
const LAM = 0.62, K = Math.PI * 2 / LAM, D2 = 1.1, L = 6, W = 4, SW = 0.3;     // 波長・すき間の位置（±D2）・かべからスクリーンまで・はばの半分・すき間のはば
const BM = (color, opacity = 1) => new THREE.MeshBasicMaterial({ color, transparent: opacity < 1, opacity, depthWrite: opacity === 1, toneMapped: false });
const amp = (x, z, sx) => { const r = Math.hypot(x - sx, z) + 0.001, q = Math.PI * SW / LAM * (x - sx) / r, s = Math.abs(q) < 1e-4 ? 1 : Math.sin(q) / q; return [r, s / Math.sqrt(r + 0.35)]; };
const inten = (x, two) => { let a = 0, b = 0; for (const sx of two ? [-D2, D2] : [-D2]) { const [r, q] = amp(x, L, sx); a += q * Math.cos(K * r); b += q * Math.sin(K * r); } return a * a + b * b; };
const NX = 400, tab = two => { const v = []; let m = 0; for (let i = 0; i <= NX; i++) { const q = inten(-W + 2 * W * i / NX, two); v.push(q); m = Math.max(m, q); } return v.map(q => q / m); }, I2 = tab(true), I1 = tab(false);
let sd = 7; const R = () => { sd = (sd * 16807) % 2147483647; return sd / 2147483647; };
// かべ（すき間2つ）。戻り値の lid を閉じると片方だけになる
function wall(s, h) {
  const M = mat(0x54648c, { roughness: 0.5 }), xs = [[-W - 0.3, -D2 - SW / 2], [-D2 + SW / 2, D2 - SW / 2], [D2 + SW / 2, W + 0.3]];
  for (const [a, b] of xs) add(s, new THREE.BoxGeometry(b - a, h, 0.16), M, [(a + b) / 2, h / 2, 0]);
  return add(s, new THREE.BoxGeometry(SW + 0.16, h + 0.02, 0.2), mat(0xe06a5a, { roughness: 0.5 }), [D2, h / 2, 0]);
}
function screenTex() { const c = document.createElement('canvas'); c.width = 512; c.height = 8; const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return { t, paint(v) { const g = c.getContext('2d'); for (let i = 0; i < 512; i++) { const q = v[Math.round(i / 511 * NX)]; g.fillStyle = `rgb(${Math.round(14 + 130 * q)},${Math.round(20 + 210 * q)},${Math.round(44 + 211 * q)})`; g.fillRect(i, 0, 1, 8); } t.needsUpdate = true; } }; }
const ARC = new THREE.TorusGeometry(1, 0.02, 6, 48, 2.1); ARC.rotateZ((Math.PI - 2.1) / 2);     // 前へ広がる弧
const BASE = { bg: 0x0b1226, fov: 32, size: 9, hemi: 1.3, sunI: 1.8, phMin: 0.1, swing: 0.1 }, B = Math.PI;

figure('fig3d-1', {
  ...BASE, cam: { tgt: [0, 0.7, 2.6], dist: 15, th: B - 0.5, ph: 0.62 }, auto: 7,
  steps: [
    { b: 'すき間が1つ', note: 'すき間を出た波は、丸く広がるだけです。スクリーンは、ぼんやり明るくなります。' },
    { b: 'すき間が2つ', note: '2つの波が重なります。山と山が重なる所は強まって明るく、山と谷が重なる所は打ち消し合って暗くなります。' },
  ],
  build(s) {
    const lid = wall(s, 1.05), nx = 150, nz = 118, z0 = -2.6, geo = new THREE.PlaneGeometry(2 * W, L - z0, nx, nz), P = geo.attributes.position, n = P.count, col = new Float32Array(n * 3), A = [new Float32Array(n * 2), new Float32Array(n * 2)]; geo.rotateX(-Math.PI / 2); geo.translate(0, 0, (L + z0) / 2); geo.setAttribute('color', new THREE.BufferAttribute(col, 3));
    for (let i = 0; i < n; i++) { const x = P.getX(i), z = P.getZ(i); if (z <= 0) { for (const a of A) { a[i * 2] = z; a[i * 2 + 1] = -1; } continue; } A.forEach((a, j) => { const [r, q] = amp(x, z, j ? D2 : -D2); a[i * 2] = r; a[i * 2 + 1] = q * Math.min(1, r / 0.5); }); }
    const m = new THREE.Mesh(geo, new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.35, side: THREE.DoubleSide })); m.frustumCulled = false; s.scene.add(m);
    const T = screenTex(), sc = new THREE.Mesh(new THREE.PlaneGeometry(2 * W, 2.3), new THREE.MeshBasicMaterial({ map: T.t, toneMapped: false })); sc.rotation.y = Math.PI; sc.position.set(0, 1.25, L + 0.02); sc.scale.x = -1; sc.material.side = THREE.DoubleSide; s.scene.add(sc); add(s, new THREE.BoxGeometry(2 * W + 0.3, 2.6, 0.12), 0x2a3557, [0, 1.25, L + 0.12]);
    // 明るい所（強め合う）と暗い所（打ち消し合う）の位置
    let dark = 0; for (let i = NX / 2; i < NX; i++) if (I2[i] < I2[i - 1] && I2[i] <= I2[i + 1]) { dark = -W + 2 * W * i / NX; break; }
    const LS = s.label('スクリーン', [W - 0.8, 2.75, L]), LB = s.label('明るい', [0, 2.65, L], { acc: true }), LD = s.label('暗い', [-dark, 1.9, L], { dk: true, pri: 1 }), LW = s.label('すき間', [D2 + 0.0, 1.35, 0]);
    let k = 0, last = -1; const c1 = new THREE.Color(0x12306b), c2 = new THREE.Color(0x9fe6ff), c = new THREE.Color();
    return (t, dt) => {
      k += ((s.step ? 1 : 0) - k) * Math.min(1, dt * 3); lid.position.y = 0.525 + k * 1.6; lid.visible = k < 0.97; const q = Math.round(k * 20); if (q !== last) { last = q; T.paint(I1.map((v, i) => v * (1 - k) * 0.75 + I2[i] * k)); }
      const w = t * 5.2; for (let i = 0; i < n; i++) { let y; if (A[0][i * 2 + 1] < 0) y = 0.42 * Math.cos(K * A[0][i * 2] - w); else y = A[0][i * 2 + 1] * Math.cos(K * A[0][i * 2] - w) + k * A[1][i * 2 + 1] * Math.cos(K * A[1][i * 2] - w); P.setY(i, y * 0.3); c.copy(c1).lerp(c2, Math.max(0, Math.min(1, 0.5 + y * 0.62))); col[i * 3] = c.r; col[i * 3 + 1] = c.g; col[i * 3 + 2] = c.b; }
      P.needsUpdate = true; geo.attributes.color.needsUpdate = true; geo.computeVertexNormals(); LB.show = LD.show = k > 0.8; LS.show = k < 0.5;
    };
  },
});

figure('fig3d-2', {
  ...BASE, cam: { tgt: [0.1, 0.55, 2.1], dist: 15, th: B - 0.3, ph: 0.4 }, auto: 7,
  steps: [
    { b: '10個', note: '1個ずつ撃つと、1個につき点が1つだけつきます。どこに当たるかは、ばらばらに見えます。', sec: 11 },
    { b: '200個', note: '点がふえると、よく当たる所と、あまり当たらない所が見えてきます。' },
    { b: '3000個', note: 'たくさん積み重なると、はっきりした縞（しま）になります。' },
    { b: '片方だけ', note: 'すき間を1つにすると、同じ3000個でも縞はできず、ぼんやり広がるだけです。' },
  ],
  build(s) {
    const lid = wall(s, 0.95), HB = 1.45, N = 3000; add(s, new THREE.BoxGeometry(2 * W + 0.3, 2 * HB + 0.3, 0.14), 0x18213d, [0, HB, L + 0.1]); const fl = add(s, new THREE.BoxGeometry(2 * W + 1, 0.12, L + 5.2), 0x1b2645, [0, -0.06, L / 2 - 1.9]); fl.castShadow = false;
    const pts = v => Array.from({ length: N }, () => { let x; do x = R(); while (R() > v[Math.round(x * NX)]); return [-W + 2 * W * x, 0.12 + R() * (2 * HB - 0.24)]; }), S2 = pts(I2), S1 = pts(I1);
    const dots = new THREE.InstancedMesh(new THREE.CircleGeometry(0.045, 8), new THREE.MeshBasicMaterial({ color: 0x9fe6ff, side: THREE.DoubleSide, toneMapped: false }), N), M = new THREE.Matrix4(); dots.frustumCulled = false; s.scene.add(dots); let set = null;
    const fill = (S, big) => { S.forEach(([x, y], i) => { const k = big; M.makeScale(k, k, 1); M.setPosition(x, y, L - 0.0 - (i % 7) * 0.0008); dots.setMatrixAt(i, M); }); dots.instanceMatrix.needsUpdate = true; };
    // 粒を出す装置
    const gun = new THREE.Group(); gun.position.set(0, 0.5, -3.1); s.scene.add(gun); const b = add(s, new THREE.CylinderGeometry(0.34, 0.34, 1.1, 28), mat(0xd9dfea, { metalness: 0.3, roughness: 0.35 }), [0, 0, 0], gun); b.rotation.x = Math.PI / 2; const tip = add(s, new THREE.CylinderGeometry(0.13, 0.2, 0.4, 20), 0x7f8db0, [0, 0, 0.72], gun); tip.rotation.x = Math.PI / 2;
    const ball = new THREE.Mesh(new THREE.SphereGeometry(0.12, 18, 14), BM(0xffe27a)), hit = new THREE.Mesh(new THREE.RingGeometry(0.1, 0.15, 28), BM(0xffe27a, 0.9)); hit.material.side = THREE.DoubleSide; s.scene.add(ball, hit);
    // すき間の先は「波」として広がる：半円の弧
    const arcs = [-D2, D2].map(x => [0, 1, 2, 3].map(i => { const a = new THREE.Mesh(ARC, BM(0x7fb8ff, 0.5)); a.rotation.x = Math.PI / 2; a.position.set(x, 0.5, 0.05); s.scene.add(a); return a; }));
    const pre = [0, 1, 2].map(() => { const a = new THREE.Mesh(ARC, BM(0xffe27a, 0.55)); a.rotation.x = Math.PI / 2; a.position.set(0, 0.5, -2.35); s.scene.add(a); return a; });      // 粒は、出たあと波のように広がって、かべにとどく
    const LN = s.label('', [0, 2 * HB + 0.35, L], { acc: true, pri: 2 }), LG = s.label('粒を1個ずつ出す', [0, 1.0, -3.1]), LW = s.label('波のように広がる', [0, 0.9, 2.3], { dk: true });
    const goal = [10, 200, 3000, 3000], from = [0, 10, 200, 0], dur = [9, 2.2, 2.6, 2.6], PERS = [0.9, 0.6, 0.6, 0.6]; let k = 1;
    return (t, dt) => {
      const i = s.step, PER = PERS[i], S = i === 3 ? S1 : S2, key = i === 3 ? 3 : i; if (set !== key) { set = key; fill(S, [2.8, 1.9, 1, 1][i]); }
      const u = Math.min(1, s.st / dur[i]), n = Math.max(from[i], Math.floor(from[i] + (goal[i] - from[i]) * (i === 0 ? u : u * u))); dots.count = n; dots.visible = n > 0; LN.set(n + '個');
      k += ((i === 3 ? 0 : 1) - k) * Math.min(1, dt * 5); lid.position.y = 0.475 + k * 1.3; lid.visible = k < 0.95;
      const p = (s.st / PER) % 1, run = i > 0 || u < 1; ball.visible = run && p < 0.16; ball.position.set(0, 0.5, -2.2 + p * 1.5); ball.scale.setScalar(1 - p / 0.2);
      pre.forEach((a, q) => { const w = p / 0.34 * 2.3 - q * 0.42; a.visible = run && p < 0.36 && w > 0.12; if (a.visible) a.scale.setScalar(w); }); LW.show = i === 0; LG.show = i < 2;
      arcs.forEach((g, j) => g.forEach((a, q) => { const w = (p - 0.34) / 0.66 * L - q * 0.42; a.visible = run && (j === 0 || i < 3) && w > 0.15 && w < L; if (a.visible) { a.scale.setScalar(w); a.material.opacity = 0.62 * (1 - w / L); } }));
      const h = S[Math.max(0, n - 1)], hp = i === 0 ? (s.st % PER) / PER : p; hit.visible = run && n > 0 && hp < 0.5; hit.position.set(h[0], h[1], L - 0.03); hit.scale.setScalar(1 + hp * 3); hit.material.opacity = 0.9 * (1 - hp * 2);
    };
  },
});
