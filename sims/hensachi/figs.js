// 偏差値：解説の3D図解。同じ70点でも、点数の山の広さ（標準偏差）と平均で、偏差値と順位が変わる（100人＝積み木100こ・正規分布の分位点から並べる）
import { THREE, figure, mat, add } from '../../assets/three/fig3d.js';
import { rbox, person } from '../../assets/three/kit3d.js';
const PC = !matchMedia('(max-width: 640px)').matches;   // PC幅は横長なので、上下が切れないように少し引く
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), lerp = (a, b, k) => a + (b - a) * k;
// 標準正規分布の分位点（上位％の計算と同じ正規分布）
const cdf = z => { let s = 0; const n = 240, h = z / n; for (let i = 0; i <= n; i++) { const x = i * h, w = i === 0 || i === n ? 1 : i % 2 ? 4 : 2; s += w * Math.exp(-x * x / 2); } return 0.5 + s * h / 3 / Math.sqrt(2 * Math.PI); };
const Zq = p => { let a = -4, b = 4; for (let i = 0; i < 40; i++) { const m = (a + b) / 2; if (cdf(m) < p) a = m; else b = m; } return (a + b) / 2; };
figure('fig3d-1', {
  bg: 0xeaf1ee, size: 6, fov: 30, hemi: 1.6, sunI: 2.1, swing: 0.1, phMin: 0,
  cam: { tgt: [0.1, PC ? 1.68 : 1.45, 0], dist: PC ? 11.2 : 10, th: 0.2, ph: 0.26 }, auto: 7,
  steps: [
    { b: '広い山', note: '点数がばらばらのテスト（標準偏差15）。70点より上の人も、まだたくさんいます。偏差値は56.7です。' },
    { b: 'ふつう', note: '山が少しせまいとき（標準偏差10）。同じ70点でも、上の人がへって、偏差値は60になります。' },
    { b: 'せまい山', note: 'みんなの点が平均の近くに集まったとき（標準偏差5）。70点はとびぬけた点で、偏差値は70です。' },
    { b: '平均75点', note: 'かんたんなテストで平均が75点（標準偏差10）なら、同じ70点でも平均より下。偏差値は45です。' },
  ],
  build(s) {
    const N = 100, DEP = 4, U = 0.415, X = p => (p - 60) / 5 * U, S = [[60, 15], [60, 10], [60, 5], [75, 10]], z = Array.from({ length: N }, (_, i) => Zq((i + 0.5) / N));
    const fl = add(s, rbox(8.2, 0.2, 3.3, 0.08), 0xd3e0da, [0, -0.1, 0.35]); fl.castShadow = false;
    // 目もり（10点ごと）
    for (let p = 20; p <= 100; p += 10) { const o = add(s, new THREE.BoxGeometry(0.03, 0.012, 2.1), 0xffffff, [X(p), 0.006, 0]); o.castShadow = false; }
    // 各場面の置き場所を先に計算
    const pos = S.map(([m, sd]) => { const cnt = {}; return z.map(q => { const p = clamp(m + sd * q, 0, 100), b = Math.round(p / 5) * 5, j = cnt[b] = (cnt[b] ?? -1) + 1; return [X(b), 0.19 + Math.floor(j / DEP) * 0.385, (j % DEP - (DEP - 1) / 2) * 0.4, m + sd * q > 70 ? 1 : 0]; }); });
    const im = new THREE.InstancedMesh(rbox(0.38, 0.36, 0.37, 0.05), mat(0xffffff, { roughness: 0.55 }), N); im.castShadow = im.receiveShadow = true; im.frustumCulled = false; s.scene.add(im);
    const cur = pos[0].map(p => [...p]), M4 = new THREE.Matrix4(), c = new THREE.Color(), blue = new THREE.Color(0x5b9fc7), org = new THREE.Color(0xf08a35);
    // 70点のあなた（手前に立つ人）と、平均の板
    const me = person({ h: 1.15, shirt: 0xd9483b, pants: 0x34495e }); me.position.set(X(70), 0, 1.32); s.scene.add(me); const ln = add(s, new THREE.BoxGeometry(0.05, 0.02, 2.6), 0xd9483b, [X(70), 0.02, 0.2]); ln.castShadow = false;
    const mean = add(s, new THREE.BoxGeometry(0.035, 4.1, 0.035), 0x37505c, [0, 2.05, -0.95]), LM = s.label('', [0, 4.2, -0.95]), LY = s.label('あなた 70点', [X(70), -0.42, 1.7]), LH = s.label('', [0, 0, 0], { acc: true, pri: 3 }), LU = s.label('', [0, 0, 0]);
    for (const p of [30, 50, 90]) s.label(p + '点', [X(p), -0.42, 1.7], { pri: -1 });
    let hv = 56.7, mv = 60, up = 25;
    return (t, dt) => {
      const k = s.step, [m, sd] = S[k], e = Math.min(1, dt * 4.2), H = 50 + 10 * (70 - m) / sd; hv += (H - hv) * e; if (Math.abs(hv - H) < 0.05) hv = H; mv += (m - mv) * e; const u = pos[k].filter(p => p[3]).length; up += (u - up) * e; if (Math.abs(up - u) < 0.4) up = u;
      for (let i = 0; i < N; i++) { const a = cur[i], b = pos[k][i]; for (let j = 0; j < 4; j++) a[j] += (b[j] - a[j]) * e; M4.makeTranslation(a[0], a[1], a[2]); im.setMatrixAt(i, M4); im.setColorAt(i, c.copy(blue).lerp(org, a[3])); } im.instanceMatrix.needsUpdate = true; im.instanceColor.needsUpdate = true;
      mean.position.x = X(mv); LM.at(X(mv), 4.2, -0.95); LM.set('平均 ' + Math.round(mv) + '点'); LH.at(X(70) + 0.7, 1.45, 1.4); LH.set('偏差値 ' + hv.toFixed(1)); LU.at(X(88), 2.2, 0); LU.set('70点より上 約' + Math.round(up) + '人'); me.userData.part.armR.rotation.z = 2.5 + Math.sin(t * 3) * 0.2;
    };
  },
});
