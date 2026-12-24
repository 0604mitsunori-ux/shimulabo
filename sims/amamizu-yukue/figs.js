// 雨水のゆくえ：解説の3D図解（①でこぼこの校庭を、水が低い所へ集まる ②つぶの大きさですき間がちがう）
import { THREE, figure, mat, add } from '../../assets/three/fig3d.js';
import { arrow } from '../../assets/three/anim3d.js';
import { tree } from '../../assets/three/kit3d.js';
const cl = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x)), mix = (a, b, k) => a + (b - a) * k, sm = x => { x = cl(x); return x * x * (3 - 2 * x); };
let seed = 41; const rnd = () => (seed = seed * 16807 % 2147483647) / 2147483647;
const im = (s, geo, m, n, sh = true) => { const o = new THREE.InstancedMesh(geo, m, n); o.castShadow = sh; o.receiveShadow = true; o.frustumCulled = false; s.scene.add(o); return o; };

// ① 地面の高さ：左おくが高く、右のみぞへ下がる。へこみが2つ
const X = 4.6, Z = 3, GX = 4.15, HO = [[-1.35, 0.85, 1.35, 0.86], [1.65, -0.6, 1.2, 0.74]];
const H = (x, z) => { let h = 1.25 - 0.17 * (x + X) - 0.04 * z + 0.42 * Math.exp(-((x + 3.1) ** 2 + (z + 1.4) ** 2) / 1.7) + 0.05 * Math.sin(x * 1.7 + z) * Math.cos(z * 1.3); for (const [a, b, r, d] of HO) h -= d * Math.exp(-((x - a) ** 2 + (z - b) ** 2) / (r * r * 0.55)); return h - 0.42 * sm((0.42 - Math.abs(x - GX)) / 0.16); };
figure('fig3d-1', {
  bg: 0xbfd6e2, size: 7, fov: 30, hemi: 1.7, swing: 0.1, phMin: 0.12, cam: { tgt: [0, 0.35, 0], dist: 12.4, th: 0.42, ph: 0.62 }, auto: 8,
  steps: [
    { b: '雨がふる', note: '雨は、校庭のどこにも同じようにふります。でも、地面には高い所と低い所があります。', cam: { tgt: [0, 0.45, 0], dist: 14.6, th: 0.36, ph: 0.54 }, sec: 6 },
    { b: '低い方へ', note: '地面に落ちた水は、その場所からいちばん低くなる向き（やじるし）へ流れます。前・後ろ・右・左、どの向きにも流れます。', cam: { tgt: [0, 0.4, 0], dist: 14.6, th: 0.24, ph: 0.8 } },
    { b: '集まる', note: 'へこんだ所には、まわりの水が集まって水たまりになります。残りの水は、さらに低いみぞへ流れていきます。', cam: { tgt: [0, 0.4, 0], dist: 14.2, th: 0.32, ph: 0.68 } },
  ],
  build(s) {
    const NX = 92, NZ = 60, g = new THREE.PlaneGeometry(X * 2, Z * 2, NX, NZ); g.rotateX(-Math.PI / 2); const p = g.attributes.position, col = new Float32Array(p.count * 3), cH = new THREE.Color(0xf0dca9), cM = new THREE.Color(0xd3ae72), cL = new THREE.Color(0x9a7146), c = new THREE.Color();
    for (let i = 0; i < p.count; i++) { const h = H(p.getX(i), p.getZ(i)); p.setY(i, h); const k = cl((h + 0.45) / 1.9); c.copy(cL).lerp(cM, cl(k * 2)).lerp(cH, cl(k * 2 - 1)); col.set([c.r, c.g, c.b], i * 3); }
    g.setAttribute('color', new THREE.BufferAttribute(col, 3)); g.computeVertexNormals(); add(s, g, mat(0xffffff, { vertexColors: true, roughness: 0.95 }));
    // 横の切り口（土）
    const W = [], E = [], side = (f, n) => { for (let i = 0; i <= n; i++) { const [x, z] = f(i / n), b = W.length / 3; W.push(x, H(x, z), z, x, -0.95, z); if (i < n) E.push(b, b + 1, b + 2, b + 2, b + 1, b + 3); } };
    side(u => [mix(-X, X, u), Z], 92); side(u => [X, mix(Z, -Z, u)], 60); side(u => [mix(X, -X, u), -Z], 92); side(u => [-X, mix(-Z, Z, u)], 60);
    const w = new THREE.BufferGeometry(); w.setAttribute('position', new THREE.Float32BufferAttribute(W, 3)); w.setIndex(E); w.computeVertexNormals(); add(s, w, mat(0x9c6f48, { side: THREE.DoubleSide, roughness: 1 }));
    for (const [x, z, h] of [[-4.0, -2.35, 1.7], [-2.2, -2.5, 1.35]]) { const t = tree({ h }); t.position.set(x, H(x, z) - 0.04, z); s.scene.add(t); }
    // 水たまり：へこみから、あふれる高さまでの広がりを先に求める
    const wm = mat(0x3f9fdc, { transparent: true, opacity: 0.82, roughness: 0.12, metalness: 0.05, depthWrite: false }), pools = HO.map(([a, b, r]) => {
      let bx = a, bz = b, lo = 9; for (let i = -10; i <= 10; i++) for (let j = -10; j <= 10; j++) { const h = H(a + i * 0.06, b + j * 0.06); if (h < lo) { lo = h; bx = a + i * 0.06; bz = b + j * 0.06; } }
      let sp = 9; for (let q = 0; q < 72; q++) { let m = -9; for (let d = 0; d < r * 1.9; d += 0.05) m = Math.max(m, H(bx + d * Math.cos(q * Math.PI / 36), bz + d * Math.sin(q * Math.PI / 36))); sp = Math.min(sp, m); }
      const P = [bx, 0, bz], I = []; for (let q = 0; q < 72; q++) { let d = 0; while (d < r * 2.2 && H(bx + d * Math.cos(q * Math.PI / 36), bz + d * Math.sin(q * Math.PI / 36)) < sp) d += 0.02; d += 0.03; P.push(bx + d * Math.cos(q * Math.PI / 36), 0, bz + d * Math.sin(q * Math.PI / 36)); I.push(0, 1 + (q + 1) % 72, 1 + q); }
      const G = new THREE.BufferGeometry(); G.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); G.setIndex(I); G.computeVertexNormals(); const m = new THREE.Mesh(G, wm); m.receiveShadow = true; s.scene.add(m); return { m, lo, sp: sp - 0.015, bx, bz, y: lo };
    });
    const gut = new THREE.Mesh(new THREE.PlaneGeometry(0.62, Z * 2), wm); gut.rotation.x = -Math.PI / 2; const gy = H(GX, 0); gut.position.set(GX, gy, 0); s.scene.add(gut);
    // 雨つぶ・流れる水
    const RN = 170, rain = im(s, new THREE.CylinderGeometry(0.012, 0.012, 0.34, 5), new THREE.MeshBasicMaterial({ color: 0xeaf7ff }), RN, false), rs = Array.from({ length: RN }, () => [(rnd() * 2 - 1) * X, (rnd() * 2 - 1) * Z, rnd()]);
    const FN = 210, fl = im(s, new THREE.SphereGeometry(0.06, 8, 6), mat(0x2b86d1, { roughness: 0.2, emissive: 0x0d3f6b, emissiveIntensity: 0.5 }), FN, false), fs = []; const born = o => { o.x = (rnd() * 2 - 1) * X * 0.97; o.z = (rnd() * 2 - 1) * Z * 0.94; o.a = 0; o.vx = o.vz = 0; return o; }; for (let i = 0; i < FN; i++) { const o = born({}); o.a = rnd() * 3; fs.push(o); }
    const gr = (x, z) => [(H(x + 0.04, z) - H(x - 0.04, z)) / 0.08, (H(x, z + 0.04) - H(x, z - 0.04)) / 0.08];
    // 流れる向きのやじるし
    const AR = []; for (let i = 0; i < 9; i++) for (let j = 0; j < 6; j++) { const x = -4.1 + i * 0.95 + (j % 2) * 0.3, z = -2.45 + j * 0.97, [a, b] = gr(x, z), L = Math.hypot(a, b); if (L < 0.09 || x > 3.6 || (x < -1.7 && z < -2)) continue; const q = arrow(0xe2512f, 0.05), l = 0.42 + Math.min(0.3, L * 0.6), dx = -a / L, dz = -b / L, up = 0.15; q.set([x, H(x, z) + up, z], [x + dx * l, H(x + dx * l, z + dz * l) + up, z + dz * l]); s.scene.add(q); AR.push(q); }
    const M = new THREE.Matrix4(), Q = new THREE.Quaternion(), V = new THREE.Vector3(), S = new THREE.Vector3(), U = new THREE.Vector3(0, 1, 0), D = new THREE.Vector3();
    const l1 = s.label('高い所', [-3.1, 1.95, -1.2]), l2 = s.label('低い所', [HO[0][0], 0.35, HO[0][1]]), l3 = s.label('水たまり', [HO[0][0], 0.55, HO[0][1]], { acc: true }), l4 = s.label('水たまり', [HO[1][0], 0.1, HO[1][1]], { acc: true, pri: -1 }), l5 = s.label('みぞ', [GX, -0.1, 1.9]); let lv = 0, ag = 0;
    return (t, dt) => {
      const k = s.step, e = Math.min(1, dt * 0.8), want = [0.25, 0.55, 1][k]; lv += (want - lv) * (dt ? e : 1); ag += ((k === 1 ? 1 : 0) - ag) * Math.min(1, dt * 4 + (dt ? 0 : 1));
      for (const q of pools) { q.y = mix(q.lo, q.sp, lv); q.m.position.y = q.y; } gut.position.y = gy + 0.03 + 0.1 * lv;
      const rk = k === 1 ? 0.35 : 1; rain.count = Math.round(RN * rk); rs.forEach((o, i) => { const u = (o[2] + t * 0.9) % 1, y = mix(4.2, H(o[0], o[1]), u); M.makeTranslation(o[0], y + 0.17, o[1]); rain.setMatrixAt(i, M); }); rain.instanceMatrix.needsUpdate = true;
      fs.forEach((o, i) => {
        if (dt) { o.a += dt; const [a, b] = gr(o.x, o.z), q = Math.min(1, dt * 3); o.vx += (-a * 3.2 - o.vx) * q; o.vz += (-b * 3.2 - o.vz) * q; const v = Math.hypot(o.vx, o.vz), f = v > 1.5 ? 1.5 / v : 1; o.x += o.vx * f * dt; o.z += o.vz * f * dt; }
        const h = H(o.x, o.z); let wet = Math.abs(o.x - GX) < 0.3; for (const q of pools) if (h < q.y - 0.02 && Math.hypot(o.x - q.bx, o.z - q.bz) < 1.7) wet = true; if (Math.abs(o.x) > X - 0.05 || Math.abs(o.z) > Z - 0.05 || o.a > 9) wet = true; if (wet && dt) o.d = (o.d || 0) + dt * 4; if ((o.d || 0) > 1) { o.d = 0; born(o); }
        const v = Math.hypot(o.vx, o.vz), z = Math.min(1, o.a * 3) * (1 - cl(o.d || 0)) + 1e-4; D.set(o.vx, 0, o.vz); if (v > 0.02) Q.setFromUnitVectors(V.set(1, 0, 0), D.normalize()); else Q.identity(); M.compose(V.set(o.x, h + 0.035, o.z), Q, S.set(z * (1 + Math.min(1.8, v * 1.6)), z * 0.7, z)); fl.setMatrixAt(i, M);
      }); fl.instanceMatrix.needsUpdate = true;
      for (const a of AR) a.grow(ag * (0.82 + 0.18 * Math.sin(t * 3))); l1.show = k < 2; l2.show = k < 2; l3.show = l4.show = k === 2; l5.show = k > 0;
    };
  },
});

// ② つぶとつぶのすき間。左＝大きいつぶ、右＝小さいつぶ（前の面を切って中を見せる）
figure('fig3d-2', {
  bg: 0xe9dfcc, size: 4.5, fov: 28, hemi: 1.6, swing: 0.07, phMin: -0.05, cam: { tgt: [0, 0.95, 0], dist: 7.4, th: 0.12, ph: 0.16 }, auto: 8,
  steps: [
    { b: 'つぶが大きい', note: 'すなのように、つぶが大きいと、つぶとつぶのすき間も大きい。水はすき間をどんどん通ります。', cam: { tgt: [-1.22, 1.0, 0], dist: 6.3, th: 0.14, ph: 0.12 } },
    { b: 'つぶが小さい', note: 'ねん土っぽい土のように、つぶが小さいと、すき間もとても小さい。水は少しずつしか進めず、上にたまります。', cam: { tgt: [1.22, 1.0, 0], dist: 6.3, th: -0.14, ph: 0.12 } },
    { b: 'くらべる', note: '同じ量の水を同時に注ぐと、つぶの大きい方は先に下まで通りぬけます。つぶの小さい方は、水がまだ上に残っています。', cam: { tgt: [0, 0.95, 0], dist: 7.4, th: 0, ph: 0.16 }, sec: 10 },
  ],
  build(s) {
    add(s, new THREE.BoxGeometry(30, 0.2, 12), 0xcfae80, [0, -0.62, 0]).castShadow = false;
    const Wd = 1.95, Ht = 1.7, M = new THREE.Matrix4(), C = new THREE.Color(), dry = new THREE.Color(0xe6c88f), wet = new THREE.Color(0x9c7a4e), dry2 = new THREE.Color(0xc49a72), wet2 = new THREE.Color(0x7d5537), glass = mat(0xa9c6d2, { transparent: true, opacity: 0.55, roughness: 0.05, depthWrite: false });
    const make = (cx, r, L, dc, cols) => {
      const px = r * 2.42, py = r * 2.12, pz = r * 2.05, nx = Math.floor((Wd - 0.02) / px), ny = Math.floor(Ht / py), P = [];
      for (let l = 0; l < L; l++) for (let j = 0; j < ny; j++) for (let i = 0; i < nx + 1; i++) { const x = -Wd / 2 + r + (Wd - 2 * r) / nx * (i + ((j + l) % 2 ? 0.5 : 0)), sc = 0.9 + rnd() * 0.14; if (x > Wd / 2 - r * 0.8) continue; P.push([cx + x + (rnd() - 0.5) * r * 0.16, r + j * py + (rnd() - 0.5) * r * 0.14, 0.3 - r - l * pz, sc]); }
      const g = im(s, new THREE.IcosahedronGeometry(r, r > 0.1 ? 3 : 1), mat(0xffffff, { roughness: 0.75 }), P.length); P.forEach((p, i) => { M.makeScale(p[3], p[3], p[3]); M.setPosition(p[0], p[1], p[2]); g.setMatrixAt(i, M); g.setColorAt(i, dc[0]); });
      add(s, new THREE.BoxGeometry(Wd + 0.14, Ht + 0.8, 0.06), 0x7a5a3c, [cx, Ht / 2 + 0.36, 0.3 - L * pz - 0.06]); for (const q of [-1, 1]) { const a = add(s, new THREE.BoxGeometry(0.05, Ht + 0.8, 0.9), glass, [cx + q * (Wd / 2 + 0.045), Ht / 2 + 0.36, -0.05]); a.castShadow = false; }
      const net = add(s, new THREE.BoxGeometry(Wd + 0.14, 0.05, 0.86), 0x6f7b82, [cx, -0.04, -0.05]), dep = L * pz + 0.05, pool = new THREE.Mesh(new THREE.BoxGeometry(Wd - 0.03, 1, dep), mat(0x3f9fdc, { transparent: true, opacity: 0.66, roughness: 0.1, depthWrite: false })); s.scene.add(pool);
      const n = r > 0.1 ? 34 : 74, dr = r > 0.1 ? 0.062 : 0.025, d = im(s, new THREE.SphereGeometry(dr, 10, 8), mat(0x1f7fd2, { roughness: 0.15, emissive: 0x0f4f8a, emissiveIntensity: 0.6 }), n, false), ds = Array.from({ length: n }, (_, i) => [i % nx, rnd(), rnd()]);
      const fall = im(s, new THREE.SphereGeometry(0.05, 8, 6), mat(0x1f7fd2, { roughness: 0.15, emissive: 0x0f4f8a, emissiveIntensity: 0.6 }), 16, false), fsd = Array.from({ length: 16 }, () => [(rnd() - 0.5) * Wd * 0.86, rnd()]);
      return { cx, r, P, g, pool, d, ds, nx, ny, py, dc, fall, fsd, z: 0.3 - r * 0.55, step: (Wd - 2 * r) / nx, set(front, vol, run, v, T) {
        const fy = Ht * (1 - front); P.forEach((p, i) => { g.setColorAt(i, C.copy(dc[0]).lerp(dc[1], cl((p[1] - fy + r) / (0.12)))); }); g.instanceColor.needsUpdate = true; pool.visible = vol > 0.01; pool.scale.y = Math.max(0.001, vol * 0.55); pool.position.set(cx, Ht + 0.02 + vol * 0.275, 0.3 - dep / 2);
        ds.forEach((o, i) => { const u = (o[1] + T * v) % 1, y = Ht * (1 - u), j = y / py - 0.5, ju = Math.floor(j), f = sm(j - ju), base = -Wd / 2 + r, x = (q => base + this.step * (o[0] + ((((q % 2) + 2) % 2) ? 1 : 0.5)))(ju), x2 = base + this.step * (o[0] + (((((ju + 1) % 2) + 2) % 2) ? 1 : 0.5)), on = y > fy && (vol > 0.02 || y < Ht * run) ? 1 : 1e-4; M.makeScale(on, on * 1.35, on); M.setPosition(cx + mix(x, x2, f), y, this.z + (o[2] - 0.5) * r * 0.4); d.setMatrixAt(i, M); }); d.instanceMatrix.needsUpdate = true;
        const dn = front >= 1 && run > 0.05; fsd.forEach((o, i) => { const u = (o[1] + T * 1.5) % 1, z = dn ? 1 : 1e-4; M.makeScale(z, z * 1.5, z); M.setPosition(cx + o[0], -0.07 - u * u * 0.5, 0); fall.setMatrixAt(i, M); }); fall.instanceMatrix.needsUpdate = true;
      } };
    };
    const A = make(-1.22, 0.2, 2, [dry, wet]), B = make(1.22, 0.066, 2, [dry2, wet2]);
    const l1 = s.label('大きいつぶ', [-1.22, 2.42, 0.3], { acc: true }), l2 = s.label('小さいつぶ', [1.22, 2.42, 0.3], { acc: true }), l3 = s.label('すき間が広い', [-1.22, -0.36, 0.4]), l4 = s.label('すき間がせまい', [1.22, -0.36, 0.4]), l5 = s.label('水が残っている', [1.22, 1.78, 0.35]), l6 = s.label('もう下まで通った', [-1.22, -0.55, 0.4]);
    return () => {
      const k = s.step, T = s.st % (k === 2 ? 10 : 8), a = cl(T / 1.6), av = cl(1 - (T - 0.3) / 4.6), b = cl(T / 10 * 0.42), bv = 1 - 0.13 * cl(T / 10); A.set(a, av, cl(1 - (T - 4.9) / 1.6), 0.62, s.st + 3); B.set(b, bv, 1, 0.035, s.st + 3);
      l1.show = k !== 1; l2.show = k !== 0; l3.show = k === 0; l4.show = k === 1; l5.show = k > 0 && T > 2; l6.show = k === 2 && T > 2.4;
    };
  },
});
