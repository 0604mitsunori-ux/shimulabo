// 遺伝的浮動：解説の3D図解。1枚目＝遺伝子20個と200個の集団で、毎世代 無作為に選び直す（ライト・フィッシャーのモデルをその場で計算）／2枚目＝びん首効果
import { THREE, figure, mat, add } from '../../assets/three/fig3d.js';
import { rbox } from '../../assets/three/kit3d.js';
const PC = !matchMedia('(max-width: 640px)').matches;   // PC幅は横長なので、上下が切れないように少し引く
const PI = Math.PI, clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), lerp = (a, b, k) => a + (b - a) * k, sm = (a, b, x) => { x = clamp((x - a) / (b - a)); return x * x * (3 - 2 * x); };
const rng = seed => () => (seed = (seed * 48271) % 2147483647) / 2147483647, CA = new THREE.Color(0xf2b02e), CB = new THREE.Color(0x3a78c9);

// ---- 1枚目：小さい集団と大きい集団 ----
const GEN = 60, sim = (n2, seed) => { const r = rng(seed); for (let i = 0; i < 9; i++) r(); let k = n2 / 2; const H = []; for (let g = 0; g <= GEN; g++) { const a = Array.from({ length: n2 }, (_, i) => i < k ? 1 : 0); for (let i = n2 - 1; i > 0; i--) { const j = Math.floor(r() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; } H.push({ k, a }); let m = 0; for (let i = 0; i < n2; i++) if (r() < k / n2) m++; k = m; } return H; };
const SM = sim(20, 3151762), LG = sim(200, 253408);
figure('fig3d-1', {
  bg: 0xeef1ea, size: 6, fov: 30, hemi: 1.6, sunI: 2.1, swing: 0.1, phMin: 0.1,
  cam: { tgt: [0, 0.1, 0.1], dist: PC ? 11.6 : 10.8, th: 0.05, ph: 0.74 }, auto: 9,
  steps: [
    { b: 'はじめ', note: 'どちらの集団も、Aとaが半分ずつ。ちがうのは、遺伝子の数だけです（20個と200個）。' },
    { b: '1世代後', note: '親の遺伝子から、くじ引きのように選び直しました。小さい集団は、1回だけでも割合が動きやすくなります。' },
    { b: '10世代後', note: 'くじ引きを10回。小さい集団では、有利でも不利でもないのに、割合が大きくかたよりました。' },
    { b: '40世代後', note: '小さい集団では、片方の遺伝子がすっかり消えました（固定）。大きい集団では、まだ両方がのこっています。' },
  ],
  build(s) {
    const S = [{ H: SM, nx: 4, nz: 5, x: -2.45, w: 1.9, r: 0.17, p: 0.4 }, { H: LG, nx: 14, nz: 15, x: 1.15, w: 4.6, r: 0.125, p: 0.3 }], TG = [0, 1, 10, 40]; const fl = add(s, rbox(8.2, 0.2, 6.0, 0.1), 0xd9dfd0, [0, -0.3, 0.1]); fl.castShadow = false;
    const M4 = new THREE.Matrix4(), Q = new THREE.Quaternion(), ax = new THREE.Vector3(1, 0, 0), P = new THREE.Vector3(), V1 = new THREE.Vector3(1, 1, 1), c = new THREE.Color();
    for (const o of S) { const n = o.n = o.H[0].a.length, D = o.nz * o.p + 0.35, W = o.nx * o.p + 0.35; o.W = W; const t = add(s, rbox(W, 0.2, D, 0.08), 0xffffff, [o.x, -0.12, -0.35]); t.castShadow = false; o.im = new THREE.InstancedMesh(new THREE.CylinderGeometry(o.r, o.r, 0.09, 24), mat(0xffffff, { roughness: 0.4, metalness: 0.1 }), n); o.im.castShadow = o.im.receiveShadow = true; o.im.frustumCulled = false; s.scene.add(o.im); o.ph = Array.from({ length: n }, (_, i) => (i * 0.618) % 1);
      const off = (o.nx * o.nz - n) / 2; o.pos = Array.from({ length: n }, (_, i) => { const row = Math.floor(i / o.nx), last = Math.floor((n - 1) / o.nx), inRow = row === last ? n - last * o.nx : o.nx, col = i % o.nx; return [o.x + (col - (inRow - 1) / 2) * o.p, -0.35 + (row - last / 2) * o.p]; });
      // Aとaの割合の帯
      o.ba = add(s, new THREE.BoxGeometry(1, 0.2, 0.34), mat(CA.getHex(), { roughness: 0.5 }), [o.x, -0.08, 2.35]); o.bb = add(s, new THREE.BoxGeometry(1, 0.2, 0.34), mat(CB.getHex(), { roughness: 0.5 }), [o.x, -0.08, 2.35]); o.f = 0.5; o.g = 0; o.u = 1; o.BW = Math.max(W, 2.0); }
    const L = S.map((o, i) => s.label(i ? 'N＝100（遺伝子200個）' : 'N＝10（20個）', [o.x + (i ? 0.1 : 0), 0.25, i ? -2.95 : -1.75])), F = S.map((o, i) => s.label('', [o.x, -0.75, 2.75], { acc: true })), LG_ = s.label('', [-2.45, 0.15, -3.0], { dk: true }); let gen = 0, wait = 0;
    s.onStep = i => { if (TG[i] <= gen) { if (TG[i] < gen) { gen = 0; S.forEach(o => { o.g = 0; o.u = 1; }); } } wait = 0; };
    return (t, dt) => {
      const T = TG[s.step], far = T - gen; wait += dt; if (far > 0 && wait > (far > 12 ? 0.09 : far > 1 ? 0.2 : 0.35)) { wait = 0; gen++; S.forEach(o => { o.g = gen; o.u = 0; }); }
      for (const o of S) { o.u = Math.min(1, o.u + dt / (T > 10 ? 0.25 : 0.55)); const now = o.H[o.g].a, prev = o.H[Math.max(0, o.g - 1)].a; for (let i = 0; i < o.n; i++) { const k = clamp(o.u * 1.6 - o.ph[i] * 0.6), y = 0.045 + Math.sin(k * PI) * 0.42, chg = now[i] !== prev[i]; P.set(o.pos[i][0], y, o.pos[i][1]); Q.setFromAxisAngle(ax, chg ? k * PI : 0); M4.compose(P, Q, V1); o.im.setMatrixAt(i, M4); o.im.setColorAt(i, c.copy((k > 0.5 ? now : prev)[i] ? CA : CB)); } o.im.instanceMatrix.needsUpdate = true; o.im.instanceColor.needsUpdate = true;
        const f = o.H[o.g].k / o.n; o.f += (f - o.f) * Math.min(1, dt * 9); if (Math.abs(o.f - f) < 0.003) o.f = f; const a = Math.max(0.0001, o.f * o.BW), b = Math.max(0.0001, (1 - o.f) * o.BW); o.ba.scale.x = a; o.ba.position.x = o.x - o.BW / 2 + a / 2; o.bb.scale.x = b; o.bb.position.x = o.x + o.BW / 2 - b / 2; }
      F.forEach((l, i) => { const o = S[i], v = Math.round(o.H[o.g].k / o.n * 100); l.set(v === 100 ? 'Aだけに（固定）' : v === 0 ? 'Aが消えた' : 'A ' + v + '%'); }); LG_.set(gen + '世代目');
    };
  },
});

// ---- 2枚目：びん首効果 ----
figure('fig3d-2', {
  bg: 0xe6eef2, size: 5, fov: 30, hemi: 1.6, sunI: 2.0, swing: 0.14, phMin: 0,
  cam: { tgt: [0, PC ? 0.3 : 0.2, 0], dist: PC ? 11.8 : 9.6, th: 0.15, ph: 0.2 }, auto: 8,
  steps: [
    { b: 'もとの集団', note: 'びんの中の玉は、集団がもつ遺伝子です。黄色のAと、青のaが、だいたい半分ずつあります。' },
    { b: '急にへる', note: '細い首を通れるのは、ほんの数個。どれが通るかはたまたまなので、割合がかたよりやすくなります。' },
    { b: 'またふえる', note: '数がもとにもどっても、かたよった割合はもどりません。青いaは、少ないままです。' },
  ],
  build(s) {
    const N = 44, R = 0.17, rn = rng(77), fl = add(s, new THREE.CylinderGeometry(3.1, 3.2, 0.2, 80), 0xcbd9df, [0, -2.45, 0]); fl.castShadow = false;
    // さかさまのびん（回転体）
    const y0 = 0.35, prof = [[0.235, -0.42], [0.235, 0.1], [0.3, 0.28], [0.72, 0.62], [1.12, 0.95], [1.22, 1.3], [1.22, 2.3], [1.12, 2.48], [0.7, 2.56], [0.01, 2.58]].map(p => new THREE.Vector2(p[0], p[1])), glass = new THREE.Mesh(new THREE.LatheGeometry(new THREE.SplineCurve(prof).getPoints(60), 60), new THREE.MeshStandardMaterial({ color: 0xbfe0ea, transparent: true, opacity: 0.3, roughness: 0.06, side: THREE.DoubleSide, depthWrite: false })); glass.position.y = y0; glass.renderOrder = 3; s.scene.add(glass); const lip = add(s, new THREE.TorusGeometry(0.25, 0.045, 14, 44), new THREE.MeshStandardMaterial({ color: 0x9fcbd8, roughness: 0.15 }), [0, y0 - 0.42, 0]); lip.rotation.x = PI / 2;
    // 受け皿
    const dish = new THREE.Mesh(new THREE.LatheGeometry([[0.01, 0], [1.25, 0], [1.5, 0.1], [1.62, 0.42], [1.56, 0.42], [1.45, 0.16], [1.2, 0.07], [0.01, 0.07]].map(p => new THREE.Vector2(...p)), 70), mat(0xffffff, { roughness: 0.4, side: THREE.DoubleSide })); dish.position.y = -2.34; dish.receiveShadow = dish.castShadow = true; s.scene.add(dish);
    // びんの中の置き場所（下から詰める）
    const spots = []; for (let l = 0; spots.length < N; l++) { const y = 0.72 + l * 0.3, rad = Math.min(1.0, 0.12 + (y - 0.35) * 0.98) - 0.02; let k = 0; for (let ring = 0; ring * 0.355 <= rad; ring++) { const n = ring === 0 ? 1 : Math.floor(2 * PI * ring * 0.355 / 0.36); for (let j = 0; j < n && spots.length < N; j++) { const a = j / n * PI * 2 + l * 0.7; spots.push([Math.cos(a) * ring * 0.355, y0 + y - 0.12, Math.sin(a) * ring * 0.355]); k++; } } }
    const kind = Array.from({ length: N }, (_, i) => i % 2); for (let i = N - 1; i > 0; i--) { const j = Math.floor(rn() * (i + 1)); [kind[i], kind[j]] = [kind[j], kind[i]]; }   // 1＝A
    const pick = (v, n) => { const a = []; for (let i = 0; i < N && a.length < n; i++) if (kind[i] === v) a.push(i); return a; }, pa = pick(1, 4), pb = pick(0, 1), pass = [pa[0], pa[1], pb[0], pa[2], pa[3]];
    const dishAt = (i, n) => { const g = i * 2.39996, r = n <= 5 ? 0.6 : 0.2 * Math.sqrt(i % 32) * 1.12, ly = i < 32 ? 0 : 0.29; return n <= 5 ? [Math.cos(i * PI * 0.4 + 0.5) * r, -2.1, Math.sin(i * PI * 0.4 + 0.5) * r] : [Math.cos(g) * r, -2.1 + ly, Math.sin(g) * r]; };
    const sg = new THREE.SphereGeometry(R, 22, 16), im = new THREE.InstancedMesh(sg, mat(0xffffff, { roughness: 0.35 }), N), id = new THREE.InstancedMesh(sg, mat(0xffffff, { roughness: 0.35 }), N), M4 = new THREE.Matrix4(), c = new THREE.Color(); for (const o of [im, id]) { o.castShadow = o.receiveShadow = true; o.frustumCulled = false; s.scene.add(o); }
    // 皿の中：はじめの5個（A4・a1）から、同じ割合でふえる（A35・a9）
    const dk = Array.from({ length: N }, (_, i) => [1, 1, 0, 1, 1][i % 5]), nA = kind.reduce((a, x) => a + x, 0), dA = dk.reduce((a, x) => a + x, 0); for (let i = 0; i < N; i++) { im.setColorAt(i, c.copy(kind[i] ? CA : CB)); id.setColorAt(i, c.copy(dk[i] ? CA : CB)); }
    const LT = s.label('もとの集団：A ' + Math.round(nA / N * 100) + '%', [0, y0 + 2.75, 0]), LN = s.label('細い首', [0.85, y0 - 0.3, 0.2], { dk: true }), LD = s.label('', [-1.95, -1.45, 0.9], { acc: true }); let gr = 0;
    return (t, dt) => {
      const k = s.step, q = k === 0 ? -1 : k === 1 ? s.st : 99; gr = clamp(gr + (k === 2 ? dt / 1.6 : -dt * 3)); let got = 0, gA = 0;
      for (let i = 0; i < N; i++) { const p = spots[i], w = pass.indexOf(i); let x = p[0], y = p[1] + Math.sin(t * 1.3 + i) * 0.006, z = p[2], sc = 1; if (w >= 0 && q >= 0) { const u = clamp((q - 0.2 - w * 0.42) / 1.15), d = dishAt(w, 5); if (u < 0.45) { const e = u / 0.45; x = lerp(p[0], 0, sm(0, 0.8, e)); z = lerp(p[2], 0, sm(0, 0.8, e)); y = lerp(p[1], y0 - 0.1, e); } else { const e = (u - 0.45) / 0.55; x = lerp(0, d[0], e); z = lerp(0, d[2], e); y = lerp(y0 - 0.1, d[1], e * e); } if (u >= 1) { got++; if (kind[i]) gA++; } if (k === 2) sc = 0.0001; } M4.makeScale(sc, sc, sc); M4.setPosition(x, y, z); im.setMatrixAt(i, M4); }
      for (let i = 0; i < N; i++) { const a = dishAt(i, 5), b = dishAt(i, N), e = sm(0, 0.5, gr), z = k !== 2 ? 0.0001 : i < 5 ? 1 : Math.max(0.0001, sm(0, 0.3, gr * 1.35 - i / N)); M4.makeScale(z, z, z); if (i < 5) M4.setPosition(lerp(a[0], b[0], e), lerp(a[1], b[1], e), lerp(a[2], b[2], e)); else M4.setPosition(b[0], b[1] + (1 - z) * 0.4, b[2]); id.setMatrixAt(i, M4); }
      im.instanceMatrix.needsUpdate = id.instanceMatrix.needsUpdate = true; LD.show = (k === 1 && got === 5) || (k === 2 && gr > 0.8); LD.set(k === 2 ? 'ふえても A ' + Math.round(dA / N * 100) + '%' : 'のこった5個：A 80%'); LN.show = k > 0;
    };
  },
});
