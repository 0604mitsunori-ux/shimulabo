// ガルトンボード：解説の3D図解。1枚目＝まん中へ行く道は多く、はしへ行く道は少ない（4段＝1・4・6・4・1）／2枚目＝段数がふえると、山がなめらかになる（C(n,k)÷2ⁿ）
import { THREE, figure, mat, add } from '../../assets/three/fig3d.js';
import { rbox } from '../../assets/three/kit3d.js';
const PC = !matchMedia('(max-width: 640px)').matches;   // PC幅は横長なので、上下が切れないように少し引く
const PI = Math.PI, clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), sm = (a, b, x) => { x = clamp((x - a) / (b - a)); return x * x * (3 - 2 * x); };
const rnd = (seed => () => (seed = (seed * 16807) % 2147483647) / 2147483647)(1889);

// ---- 1枚目：道の数 ----
figure('fig3d-1', {
  bg: 0x1d2a3a, size: 6, fov: 30, hemi: 1.4, sunI: 2.0, swing: 0.16, phMin: 0,
  cam: { tgt: [0, PC ? 1.42 : 1.55, 0.5], dist: PC ? 14.2 : 11.3, th: 0.4, ph: 0.16 }, auto: 7,
  steps: [
    { b: 'はし', note: 'いちばん左に落ちるには、4回とも左へ行くしかありません。道は、たったの1本です。', cam: { th: 0.34 } },
    { b: 'となり', note: '1つとなりは、4回のうち1回だけ右。何回目に右へ行くかで、道が4本できます。', cam: { th: 0.38 } },
    { b: 'まん中', note: 'まん中は、右2回・左2回。そのならび方は6通りあります。いちばん多い道です。', cam: { th: 0.42 } },
    { b: 'ぜんぶ', note: '16本の道を、玉1こずつ通ると、1・4・6・4・1の山に。道の多いまん中が高くなります。', cam: { th: 0.24 } },
  ],
  build(s) {
    const N = 4, DX = 1.2, DY = 0.72, Y0 = 4.05, zb = -0.35; const bd = add(s, rbox(6.7, 5.7, 0.2, 0.12), 0x3d566f, [0, 1.75, zb - 0.1]); bd.castShadow = false; const fl = add(s, rbox(6.9, 0.16, 2.9, 0.06), 0x2a3c50, [0, -1.12, 0.95]); fl.castShadow = false;
    const pm = mat(0xf0d9a8, { metalness: 0.2, roughness: 0.35 }); for (let r = 0; r < N; r++) for (let c = 0; c <= r; c++) { const o = add(s, new THREE.CylinderGeometry(0.085, 0.085, 2.1, 20), pm, [(c - r / 2) * DX, Y0 - r * DY, zb + 1.05]); o.rotation.x = PI / 2; o.castShadow = false; }
    // しきり
    for (let k = 0; k <= N + 1; k++) { const o = add(s, new THREE.BoxGeometry(0.06, 1.65, 2.1), mat(0x86a3c0, { transparent: true, opacity: 0.6 }), [(k - (N + 1) / 2) * DX, -0.24, zb + 1.05]); o.castShadow = false; }
    // すべての道（16通り）を、行き先ごとに奥から手前へならべる
    const COL = [0x57b8e8, 0x6bd0a0, 0xffc247, 0xf59a57, 0xef6f7f], paths = []; for (let b = 0; b < 16; b++) { const d = [0, 1, 2, 3].map(i => b >> (3 - i) & 1); paths.push({ d, k: d.reduce((a, x) => a + x, 0) }); } const seen = [0, 0, 0, 0, 0], tot = [1, 4, 6, 4, 1];
    for (const p of paths) { const j = p.j = seen[p.k]++, z = zb + 0.22 + (tot[p.k] === 1 ? 0.8 : j * 1.75 / (tot[p.k] - 1)); p.z = z; const P = [new THREE.Vector3(0, Y0 + 0.75, z)]; let x = 0; p.d.forEach((q, r) => { const y = Y0 - r * DY; P.push(new THREE.Vector3(x + (q ? 0.09 : -0.09), y + 0.24, z)); x += (q ? 1 : -1) * DX / 2; P.push(new THREE.Vector3(x - (q ? 1 : -1) * 0.12, y - 0.06, z)); }); P.push(new THREE.Vector3(x, 0.55, z), new THREE.Vector3(x, 0.2, z)); p.c = new THREE.CatmullRomCurve3(P, false, 'centripetal'); p.x = x;
      p.t = new THREE.Mesh(new THREE.TubeGeometry(p.c, 90, 0.035, 8), new THREE.MeshBasicMaterial({ color: COL[p.k], toneMapped: false })); s.scene.add(p.t); p.n = p.t.geometry.index.count; p.b = add(s, new THREE.SphereGeometry(0.165, 22, 16), mat(COL[p.k], { roughness: 0.3, emissive: COL[p.k], emissiveIntensity: 0.25 })); }
    const L = tot.map((n, k) => s.label(n + '本', [(k - 2) * DX, PC ? -1.5 : -1.62, 2.0], { dk: true })), LT = s.label('左 ← 1回ごとに → 右', [-2.1, Y0 + 0.35, 0.2], { dk: true });
    return (t, dt) => {
      const st = s.step, q = s.st; for (const p of paths) { const on = st === 3 || p.k === st, dl = st === 3 ? ((p.k * 3 + p.j) % 16) * 0.1 : p.j * 0.32, u = clamp((q - 0.15 - dl) / 1.25); p.t.visible = on && u > 0.01; p.t.material.transparent = st === 3; p.t.material.opacity = st === 3 ? 0.32 : 1; p.t.geometry.setDrawRange(0, Math.floor(p.n / 48 * clamp(u) ) * 48);
        p.b.visible = on; if (st === 3) { const e = u >= 1 ? sm(0, 0.35, q - 0.15 - dl - 1.25) : 0; if (u < 1) p.c.getPointAt(u, p.b.position); else { const a = p.c.getPointAt(1), z = zb + 1.35; p.b.position.set(p.x + (a.x - p.x) * (1 - e), 0.2 + (-0.87 + p.j * 0.33 - 0.2) * e, a.z + (z - a.z) * e); } } else { const v = q < dl + 1.4 ? u : ((q - dl - 1.4) * 0.45) % 1; p.c.getPointAt(clamp(v), p.b.position); } p.b.visible = on && u > 0; }
      L.forEach((l, k) => { l.show = st === 3 || k === st; }); LT.show = st < 3;
    };
  },
});

// ---- 2枚目：段数と山の形 ----
figure('fig3d-2', {
  bg: 0xf1ede4, size: 6, fov: 30, hemi: 1.6, sunI: 2.1, swing: 0.1, phMin: 0,
  cam: { tgt: [0, PC ? 1.3 : 1.0, 0], dist: PC ? 12 : 11.2, th: 0.14, ph: 0.14 }, auto: 8,
  steps: [
    { b: '5段', note: '5段だと、落ちる場所は6つ。山はカクカクしていて、両はしにも落ちます。' },
    { b: '10段', note: '10段にすると、落ちる場所が11にふえ、釣り鐘らしい形になってきます。' },
    { b: '20段', note: '20段。山はほぼなめらかで、赤い線（正規分布）とかさなります。両はしには、めったに落ちません。' },
  ],
  build(s) {
    const NS = [5, 10, 20], MX = 20, G = 0.335, base = -1.55, HS = 8.2, top = 1.35, DY = 0.148; const fl = add(s, rbox(7.8, 0.18, 1.7, 0.07), 0xd9d1c0, [0, base - 0.09, 0]); fl.castShadow = false; const bk = add(s, rbox(7.5, 5.5, 0.12, 0.08), 0xe3dccd, [0, 1.2, -0.46]); bk.castShadow = false;
    const P = NS.map(n => { const a = [1]; for (let k = 1; k <= n; k++) a.push(a[k - 1] * (n - k + 1) / k); return a.map(x => x / 2 ** n); });
    const bars = new THREE.InstancedMesh(new THREE.BoxGeometry(G * 0.88, 1, 0.62), mat(0xffffff, { roughness: 0.5 }), MX + 1), pegs = new THREE.InstancedMesh(new THREE.CylinderGeometry(0.035, 0.035, 0.5, 10), mat(0x7a6a55, { roughness: 0.4 }), 210), NB = 26, balls = new THREE.InstancedMesh(new THREE.SphereGeometry(0.085, 14, 10), mat(0xe4572e, { roughness: 0.35 }), NB); for (const o of [bars, pegs, balls]) { o.castShadow = o.receiveShadow = true; o.frustumCulled = false; s.scene.add(o); }
    const rot = new THREE.Matrix4().makeRotationX(PI / 2), M4 = new THREE.Matrix4(), c = new THREE.Color(), lo = new THREE.Color(0x9cc6d8), hi = new THREE.Color(0x2b7f9e), h = new Float32Array(MX + 1);
    // 段は上でなく、下の受け皿に近いほうからそろえる
    const Y = (n, r) => top + (n - r) * DY; let nCur = 0; const setP = n => { let i = 0; for (let r = 0; r < n; r++) for (let k = 0; k <= r; k++) { M4.makeTranslation((k - r / 2) * G, Y(n, r), -0.1).multiply(rot); pegs.setMatrixAt(i++, M4); } pegs.count = i; pegs.instanceMatrix.needsUpdate = true; };
    // 正規分布の線（平均 n/2・分散 n/4）
    const curve = NS.map(n => { const pt = []; for (let i = 0; i <= 120; i++) { const x = -3.55 + 7.1 * i / 120, k = x / G, v = n / 4; pt.push(new THREE.Vector3(x, base + HS * Math.exp(-k * k / 2 / v) / Math.sqrt(2 * PI * v), 0.42)); } const o = new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pt), 160, 0.028, 8), new THREE.MeshBasicMaterial({ color: 0xd8372a, toneMapped: false })); s.scene.add(o); return o; });
    const B = Array.from({ length: NB }, (_, i) => ({ u: -i / NB, d: [] })), LN = s.label('', [0, 0, 0], { acc: true }), LC = s.label('赤い線＝正規分布', [2.35, -0.35, 0.4]), LE = s.label('', [0, 0, 0]);
    return (t, dt) => {
      const st = s.step, n = NS[st]; if (n !== nCur) { nCur = n; setP(n); B.forEach((b, i) => { b.u = -i / NB; }); }
      for (let i = 0; i <= MX; i++) { const inn = i <= n, w = inn ? P[st][i] * HS : 0; h[i] += (w - h[i]) * Math.min(1, dt * 5); const x = (i - n / 2) * G, y = Math.max(0.0005, h[i]); M4.makeScale(inn ? 1 : 0.0001, y, 1); M4.setPosition(x, base + y / 2, 0); bars.setMatrixAt(i, M4); bars.setColorAt(i, c.copy(lo).lerp(hi, clamp(h[i] / 1.6))); } bars.instanceMatrix.needsUpdate = true; bars.instanceColor.needsUpdate = true;
      curve.forEach((o, i) => { o.visible = i === st && s.st > 0.5; });
      B.forEach((b, i) => { b.u += dt * 0.36; if (b.u >= 1 || !b.d.length || b.n !== n) { if (b.u >= 1) b.u -= 1; b.n = n; b.d = Array.from({ length: n }, () => rnd() < 0.5 ? -1 : 1); } const hide = b.u < 0; let x = 0, y = 0; const q = b.u * (n + 3), r = Math.floor(q), f = q - r; if (r < n) { for (let j = 0; j < r; j++) x += b.d[j] * G / 2; x += b.d[r] * G / 2 * f; y = Y(n, r) + 0.12 + 0.05 * Math.sin(f * PI) - DY * f; } else { for (let j = 0; j < n; j++) x += b.d[j] * G / 2; const k = Math.round(x / G + n / 2), y1 = base + P[st][k] * HS + 0.08, y0 = Y(n, n) + 0.12, w = (q - n) / 3; y = y0 + (y1 - y0) * w * w; } const z = hide ? 0.0001 : 1; M4.makeScale(z, z, z); M4.setPosition(x, y, 0.02); balls.setMatrixAt(i, M4); }); balls.instanceMatrix.needsUpdate = true;
      LN.set('くぎ ' + n + '段'); LN.at(st === 2 ? -2.5 : -1.9, 3.35, 0); LE.set(st === 0 ? 'はし：1つ約3%' : st === 1 ? 'はし：1つ約0.1%' : 'はし：ほぼ0%'); LE.at([-2.1, -2.75, -2.9][st], base + 0.4, 0.4); LC.show = s.st > 0.5;
    };
  },
});
