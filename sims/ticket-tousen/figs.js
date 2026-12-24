// チケット当選確率：解説の3D図解。1枚目＝全部外れる確率は 0.9×0.9×… と「残りの1割ずつ」へる／2枚目＝100人が同じ口数を申しこんだら、何人が当たるか
import { THREE, figure, mat, add } from '../../assets/three/fig3d.js';
import { rbox } from '../../assets/three/kit3d.js';
const PC = !matchMedia('(max-width: 640px)').matches;   // PC幅は横長なので、上下が切れないように少し引く
const PI = Math.PI, clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), sm = (a, b, x) => { x = clamp((x - a) / (b - a)); return x * x * (3 - 2 * x); };
const rnd = (seed => () => (seed = (seed * 16807) % 2147483647) / 2147483647)(20261224);

// ---- 1枚目：まだ外れている割合の階段（倍率10倍） ----
figure('fig3d-1', {
  bg: 0x262b45, size: 6, fov: 30, hemi: 1.5, sunI: 2.0, swing: 0.1, phMin: 0,
  cam: { tgt: [-2.55, 1.3, 0], dist: PC ? 8.6 : 7.4, th: 0.16, ph: 0.24 }, auto: 7,
  steps: [
    { b: '1口', note: '倍率10倍なら、1口で当たるのは10%。のこりの90%は、まだ外れたままです。', cam: { tgt: [-2.55, 1.3, 0], dist: PC ? 8.6 : 7.4 } },
    { b: '2口', note: '2口目で当たるのは「のこり90%」の1割、つまり9%。10%がまるごと足されるわけではありません。', cam: { tgt: [-2.2, 1.3, 0], dist: PC ? 8.7 : 7.6 } },
    { b: '3口', note: '3口目は、のこり81%の1割。全部外れるのは 0.9×0.9×0.9＝約73%、当たるのは約27%です。', cam: { tgt: [-1.9, 1.3, 0], dist: PC ? 8.8 : 7.8 } },
    { b: '10口', note: '10口でも、全部外れる人が約35%のこります。「10倍だから10口で必ず当たる」ではありません。', cam: { tgt: [0.1, 1.35, 0], dist: 10.4 } },
  ],
  build(s) {
    const N = 10, H = 3, W = 0.52, GP = 0.62, x0 = -(N) / 2 * GP + 0.0, X = i => x0 + i * GP, fl = add(s, rbox(7.6, 0.2, 2.3, 0.08), 0x3b4266, [0, -0.1, 0]); fl.castShadow = false; const NS = [1, 2, 3, 10];
    const miss = mat(0x8d98bd, { roughness: 0.6 }), hit = mat(0xffb52e, { roughness: 0.4, emissive: 0xff9a00, emissiveIntensity: 0.18 }), hit2 = mat(0xe8893a, { roughness: 0.5 });
    // 柱 i＝i口申しこんだあと。下＝全部外れる 0.9^i、上＝当たる（うすい金＝前の口まで、明るい金＝今の口で新しく）
    const col = []; for (let i = 0; i <= N; i++) { const q = 0.9 ** i, a = i ? 0.9 ** (i - 1) - q : 0, b = i ? 1 - 0.9 ** (i - 1) : 0, g = new THREE.Group(); g.position.x = X(i); s.scene.add(g); const mk = (y0, h, m) => { if (h < 0.001) return null; const o = add(s, new THREE.BoxGeometry(W, h * H - 0.018, 0.95), m, [0, (y0 + h / 2) * H, 0], g); return o; }; const o1 = mk(0, q, miss), o2 = mk(q, a, hit), o3 = mk(q + a, b, hit2); col.push({ g, o1, o2, o3, u: i ? 0 : 1, q, a }); }
    const L = s.label('', [0, 0, 0], { dk: true }), LH = s.label('', [0, 0, 0], { acc: true }), L0 = s.label('0口', [X(0), -0.55, 0.6], { dk: true }), LN = s.label('', [0, 0, 0]);
    // 光る切り分け線（のこりの1割）
    const ring = add(s, new THREE.BoxGeometry(W + 0.09, 0.03, 1.04), new THREE.MeshBasicMaterial({ color: 0xffffff })); ring.castShadow = false;
    return (t, dt) => {
      const n = NS[s.step]; col.forEach((c, i) => { const want = i <= n ? 1 : 0, del = s.step === 3 ? Math.max(0, i - 3) * 0.12 : 0; if (want) { if (s.st > del) c.u = Math.min(1, c.u + dt / 0.6); } else c.u = Math.max(0, c.u - dt * 3); const e = 1 - (1 - c.u) ** 3; c.g.visible = c.u > 0.001; c.g.scale.set(1, Math.max(0.001, e), 1); if (c.o2) { const k = i === n ? Math.max(0, Math.sin(t * 3)) * 0.05 : 0; c.o2.position.z = i === n ? 0.1 + k : 0; } });
      const q = 0.9 ** n, x = X(n); const show = col[n].u > 0.9; L.show = LH.show = LN.show = ring.visible = show; ring.position.set(x, q * H, 0.1);
      L.at(x, q * H * 0.5 - 0.2, 0.6); L.set('全部外れる ' + (q * 100).toFixed(q > 0.8 && n < 3 ? 0 : 1) + '%'); LH.at(x, H + 0.1, 0.4); LH.set('当たる ' + ((1 - q) * 100).toFixed(n < 3 ? 0 : 1) + '%'); LN.at(n > 5 ? x - 0.35 : x, -0.55, 0.6); LN.set(n + '口');
    };
  },
});

// ---- 2枚目：100人が申しこんだら ----
figure('fig3d-2', {
  bg: 0x1f2440, size: 6.5, fov: 30, hemi: 1.45, sunI: 2.0, swing: 0.12, phMin: 0.1,
  cam: { tgt: [0, PC ? 0 : 0.35, 0.25], dist: PC ? 13.8 : 12.2, th: 0.3, ph: 0.62 }, auto: 7,
  steps: [
    { b: '1口ずつ', note: '100人が1口ずつ申しこみました。光る台に上がったのが、1回でも当たった人です。' },
    { b: '3口ずつ', note: '1人が3口ずつにふやすと、当たった人もふえます。それでも、まだの人のほうが多くいます。' },
    { b: '10口ずつ', note: '10口ずつ申しこんだとき。倍率10倍なら、3人に2人くらいが1回は当たる計算です。' },
    { b: '20口ずつ', note: '20口ずつ。ほとんどの人が当たっても、倍率が高いと「まだ」の人がのこります。' },
  ],
  ctl: [{ id: 'r', label: '倍率', min: 2, max: 50, step: 1, val: 10, fmt: v => v + '倍' }],
  build(s) {
    const fl = add(s, rbox(7.5, 0.24, 7.5, 0.12), 0x323a60, [0, -0.12, 0]); fl.castShadow = false; const NS = [1, 3, 10, 20], n = 100, P = 0.7, M4 = new THREE.Matrix4(), c = new THREE.Color(), grey = new THREE.Color(0x7d88ad), gold = new THREE.Color(0xffb52e), skinG = new THREE.Color(0xaab2cc), skinH = new THREE.Color(0xf6d3ae), padG = new THREE.Color(0x3d4670), padH = new THREE.Color(0xffd35c);
    const im = (g, m) => { const o = new THREE.InstancedMesh(g, m, n); o.castShadow = o.receiveShadow = true; o.frustumCulled = false; s.scene.add(o); return o; }, body = im(new THREE.CapsuleGeometry(0.135, 0.26, 5, 12), mat(0xffffff, { roughness: 0.55 })), head = im(new THREE.SphereGeometry(0.13, 16, 12), mat(0xffffff, { roughness: 0.6 })), pad = im(new THREE.CylinderGeometry(0.29, 0.31, 1, 24), mat(0xffffff, { roughness: 0.6 })), tk = im(new THREE.BoxGeometry(0.3, 0.16, 0.02), new THREE.MeshBasicMaterial({ color: 0xfff3c8, toneMapped: false })); tk.castShadow = false;
    // 当たる順番（運）は、まぜた順で決めておく
    const ord = Array.from({ length: n }, (_, i) => i); for (let i = n - 1; i > 0; i--) { const j = Math.floor(rnd() * (i + 1)); [ord[i], ord[j]] = [ord[j], ord[i]]; } const rank = []; ord.forEach((p, i) => { rank[p] = i; }); const z = new Float32Array(n);
    const LA = s.label('', [-1.2, 2.0, -3.2], { acc: true }), LB = s.label('', [1.6, -0.5, 3.9], { dk: true }); let shown = 0;
    return (t, dt) => {
      const k = NS[s.step], p = 1 - (1 - 1 / s.v.r) ** k, win = Math.round(p * 100); shown += (win - shown) * Math.min(1, dt * 5); if (Math.abs(shown - win) < 0.4) shown = win;
      for (let i = 0; i < n; i++) { const x = (i % 10 - 4.5) * P, zz = (Math.floor(i / 10) - 4.5) * P, w = rank[i] < win ? 1 : 0; z[i] += (w - z[i]) * Math.min(1, dt * (4 + (i % 7) * 0.5)); const e = z[i], h = 0.04 + 0.36 * e, y = h + Math.abs(Math.sin(t * 3 + i)) * 0.07 * e; M4.makeScale(1, h, 1); M4.setPosition(x, h / 2, zz); pad.setMatrixAt(i, M4); M4.makeTranslation(x, y + 0.26, zz); body.setMatrixAt(i, M4); M4.makeTranslation(x, y + 0.62, zz); head.setMatrixAt(i, M4); const q = Math.max(0.0001, e); M4.makeScale(q, q, q); M4.setPosition(x + 0.02, y + 0.9, zz); tk.setMatrixAt(i, M4); body.setColorAt(i, c.copy(grey).lerp(gold, e)); head.setColorAt(i, c.copy(skinG).lerp(skinH, e)); pad.setColorAt(i, c.copy(padG).lerp(padH, e)); }
      for (const o of [body, head, pad, tk]) { o.instanceMatrix.needsUpdate = true; if (o.instanceColor) o.instanceColor.needsUpdate = true; }
      LA.set('当たった人 約' + Math.round(shown) + '人'); LB.set('まだの人 約' + (100 - Math.round(shown)) + '人');
    };
  },
});
