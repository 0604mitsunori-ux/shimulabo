// 感染の広がり：解説の3D図解（①1人が何人にうつすか＝R₀ ②免疫のある人が、うつる道をふさぐ）。どちらも同じ40人の輪（1→3→9→27）を使う
import { THREE, figure, mat, add } from '../../assets/three/fig3d.js';
const cl = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x)), sm = x => { x = cl(x); return x * x * (3 - 2 * x); }, TAU = Math.PI * 2;
const RR = [0, 1.35, 2.65, 3.95], P = [{ g: 0, a: 0, x: 0, z: 0, p: -1, c: 0 }];       // g＝何番目の輪、p＝親、c＝親から見て何人目（0〜2）
for (let g = 1; g < 4; g++) { const n = 3 ** g, b = (3 ** g - 1) / 2; for (let i = 0; i < n; i++) { const a = (i + 0.5) / n * TAU + 0.5; P.push({ g, a, x: Math.cos(a) * RR[g], z: Math.sin(a) * RR[g], p: (b - 3 ** (g - 1)) + Math.floor(i / 3), c: i % 3 }); } }
const GRAY = new THREE.Color(0x929da6), RED = new THREE.Color(0xe2402f), BLUE = new THREE.Color(0x2f7fd0);
// 人の列と、うつる道を描く。state[i]＝0:まだ 1:感染 2:免疫
function crowd(s, shields) {
  add(s, new THREE.CylinderGeometry(4.55, 4.4, 0.3, 90), [mat(0xb9c4c0), mat(0xdde6d4), mat(0xb9c4c0)], [0, -0.15, 0]).castShadow = false; for (const r of [1, 2, 3]) { const q = add(s, new THREE.TorusGeometry(RR[r], 0.012, 6, 120), 0xb9c6b4, [0, 0.005, 0]); q.rotation.x = Math.PI / 2; q.castShadow = false; }
  const N = P.length, inst = (geo, m, n = N, sh = true) => { const o = new THREE.InstancedMesh(geo, m, n); o.castShadow = sh; o.receiveShadow = true; o.frustumCulled = false; s.scene.add(o); return o; };
  const body = inst(new THREE.CapsuleGeometry(0.17, 0.3, 5, 14), mat(0xffffff, { roughness: 0.6 })), head = inst(new THREE.SphereGeometry(0.15, 18, 13), mat(0xffffff, { roughness: 0.6 })), skin = new THREE.Color(0xf0c39d);
  const link = inst(new THREE.CylinderGeometry(0.045, 0.045, 1, 8), new THREE.MeshBasicMaterial({ color: 0xe2402f }), N, false), tip = inst(new THREE.SphereGeometry(0.1, 12, 9), new THREE.MeshBasicMaterial({ color: 0xff6a4d }), N, false);
  const sh = shields ? inst(new THREE.CylinderGeometry(0.36, 0.36, 0.62, 20, 1, true, -0.95, 1.9), mat(0x4aa3ef, { transparent: true, opacity: 0.72, side: THREE.DoubleSide, roughness: 0.15, emissive: 0x1a4f86, emissiveIntensity: 0.4, depthWrite: false }), N, false) : null;
  const M = new THREE.Matrix4(), Q = new THREE.Quaternion(), V = new THREE.Vector3(), S = new THREE.Vector3(), D = new THREE.Vector3(), Y = new THREE.Vector3(0, 1, 0), C = new THREE.Color(), GEN = 1.35;
  // st(i)＝はじめの状態。t＝場面が始まってからの秒
  return (state, t, wall) => {
    let n = 0; const inf = new Array(N).fill(-1); inf[0] = 0.2;
    P.forEach((p, i) => {
      if (i) { const pi = inf[p.p], go = pi >= 0 && state(i) !== 0; let k = 0; if (go) { const t0 = pi + 0.35, im = state(i) === 2; k = cl((t - t0) / 0.8); if (!im) inf[i] = t0 + 0.8; const o = P[p.p], e = im ? 0.62 : 0.86, a0 = 0.14, len = Math.hypot(p.x - o.x, p.z - o.z), kk = a0 + (e - a0) * sm(k); D.set(p.x - o.x, 0, p.z - o.z).normalize(); Q.setFromUnitVectors(Y, D); const L = Math.max(1e-3, (kk - a0) * len), m = (a0 + kk) / 2; M.compose(V.set(o.x + (p.x - o.x) * m, 0.3, o.z + (p.z - o.z) * m), Q, S.set(1, L, 1)); link.setMatrixAt(i, M); const z = k > 0.01 ? (k < 1 || im ? 1 + 0.15 * Math.sin(wall * 6) : 0.01) : 0.001; M.makeScale(z, z, z); M.setPosition(o.x + (p.x - o.x) * kk, 0.3, o.z + (p.z - o.z) * kk); tip.setMatrixAt(i, M); } if (!go || k <= 0.01) { M.makeScale(1e-4, 1e-4, 1e-4); M.setPosition(p.x, 0, p.z); link.setMatrixAt(i, M); tip.setMatrixAt(i, M); } }
      else { M.makeScale(1e-4, 1e-4, 1e-4); link.setMatrixAt(0, M); tip.setMatrixAt(0, M); }
      const on = inf[i] >= 0 && t > inf[i], r = on ? cl((t - inf[i]) / 0.35) : 0, im = state(i) === 2; if (on) n++; C.copy(im ? BLUE : GRAY).lerp(RED, r); body.setColorAt(i, C); head.setColorAt(i, C.copy(skin).lerp(im ? BLUE : GRAY, 0.25).lerp(RED, r * 0.45)); const b = 1 + 0.35 * Math.sin(Math.PI * r) * (r < 1 ? 1 : 0); M.makeScale(b, b, b); M.setPosition(p.x, 0.33 * b, p.z); body.setMatrixAt(i, M); M.setPosition(p.x, 0.75 * b, p.z); head.setMatrixAt(i, M);
      if (sh) { const o = P[Math.max(0, p.p)], z = im ? 1 : 1e-4; D.set(o.x - p.x, 0, o.z - p.z).normalize(); Q.setFromAxisAngle(Y, Math.atan2(D.x, D.z)); M.compose(V.set(p.x + D.x * 0.02, 0.42, p.z + D.z * 0.02), Q, S.set(z, z, z)); sh.setMatrixAt(i, M); }
    });
    for (const o of [body, head, link, tip, sh]) if (o) { o.instanceMatrix.needsUpdate = true; if (o.instanceColor) o.instanceColor.needsUpdate = true; } return n;
  };
}
const CAM = { tgt: [0, 0.2, 0.25], dist: 13, th: 0.12, ph: 0.66 };
figure('fig3d-1', {
  bg: 0xdfe8ee, size: 6, fov: 30, hemi: 1.75, swing: 0.1, phMin: 0.25, cam: CAM, auto: 8,
  steps: [
    { b: '1人に', note: '1人が1人にうつすだけなら、感染中の人はいつも1人ぶん。人数はふくらみません。1を下まわると、だんだん消えていきます。' },
    { b: '2人に', note: '1人が2人にうつすと、1人→2人→4人→8人と倍々にふえていきます。' },
    { b: '3人に', note: '1人が3人にうつすと、1人→3人→9人→27人。「1人が何人にうつすか」が少しふえるだけで、広がり方は大きく変わります。' },
  ],
  build(s) {
    const draw = crowd(s, false), l0 = s.label('はじめの1人', [0, 0.95, 0], { acc: true }), l1 = s.label('', [0, 1.3, -4.1], { pri: 2, dk: true });
    return t => { const k = s.step + 1, n = draw(i => { let q = i; while (q > 0) { if ((k === 1 && P[q].c !== 1) || (k === 2 && P[q].c === 1)) return 0; q = P[q].p; } return 1; }, s.st, t); l1.set('感染した人の合計 ' + n + '人'); l0.show = s.st < 1.1; };
  },
});
figure('fig3d-2', {
  bg: 0xdce9ea, size: 6, fov: 30, hemi: 1.75, swing: 0.1, phMin: 0.25, cam: CAM, auto: 8,
  steps: [
    { b: '免疫なし', note: '1人が3人にうつす病気。免疫のある人がいないと、1人→3人→9人→27人と広がります。' },
    { b: '3人に2人', note: '会う3人のうち2人に免疫があると、うつるのは1人だけ。感染中の人はふえなくなります。これが、表の「R₀＝3なら67%」の意味です。' },
    { b: 'もっと多い', note: '免疫のある人がもっと多いと、うつせる相手がいなくなって流行はとまります。灰色の「免疫のない人」にも、うつる道がとどきません。' },
  ],
  build(s) {
    const draw = crowd(s, true), l0 = s.label('はじめの1人', [0, 0.95, 0], { acc: true }), l1 = s.label('', [0, 1.3, -4.1], { pri: 2, dk: true }), far = f => P.filter(p => p.g === 3 && f(p)).sort((a, b) => b.z - a.z)[0], qb = far(p => p.c === 1 && p.x < 0.6), qa = far(p => p.c !== 1 && p.x > qb.x + 2), l2 = s.label('免疫のある人', [qa.x, 0.98, qa.z], { pri: 1 }), l3 = s.label('守られた人', [qb.x, 0.98, qb.z], { acc: true });
    // 免疫のある人：3人のうち2人（c が 0 と 2）。もっと多い＝2番目の輪で全員
    const st = [i => 1, i => P[i].c === 1 ? 1 : 2, i => P[i].c === 1 && P[i].g !== 2 ? 1 : 2];
    const show = (k, i) => { return !k || !i ? 1 : st[k](i); };
    return t => { const k = s.step, n = draw(i => show(k, i), s.st, t); l1.set('感染した人の合計 ' + n + '人'); l0.show = s.st < 1.1; l2.show = k > 0; l3.show = k > 0 && s.st > 3.4; };
  },
});
