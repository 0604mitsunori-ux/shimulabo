// 血圧の判定：解説の3D図解。心臓（左心室）と大動脈を半分に切って見る。縮む時＝上の血圧、ふくらむ時＝下の血圧
import { THREE, figure, mat, add, flow } from '../../assets/three/fig3d.js';
import { arrow } from '../../assets/three/anim3d.js';
const PI = Math.PI, lerp = (a, b, k) => a + (b - a) * k, clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), sm = (a, b, x) => { x = clamp((x - a) / (b - a)); return x * x * (3 - 2 * x); };
const rnd = (seed => () => (seed = (seed * 16807) % 2147483647) / 2147483647)(1207), V = (x, y, z) => new THREE.Vector3(x, y, z);
figure('fig3d-1', {
  bg: 0xf3ebe8, size: 5, fov: 30, hemi: 1.75, sunI: 2.1, swing: 0.1, phMin: -0.3,
  cam: { tgt: [0.3, -0.05, 0], dist: 10.7, th: 0.14, ph: 0.1 }, auto: 8,
  steps: [
    { b: 'ちぢむ＝上', note: '心臓が縮んで、血液を押し出す時。血管のかべをいちばん強くおします。これが「上の血圧」（収縮期）です。' },
    { b: 'ふくらむ＝下', note: '心臓がふくらんで、次の血液をためる時。広がっていた血管がもどりながら血液を送るので、力は0になりません。いちばん下がった値が「下の血圧」（拡張期）です。', sec: 10 },
    { b: 'くり返し', note: '1回の拍動ごとに、力は上と下の間を行ったり来たりします。だから血圧は、2つの数字で表します。' },
  ],
  build(s) {
    const cx = -1.15, cy = -0.55;
    // 左心室：半分に切った厚いかべの袋。k＝縮みぐあい（0＝ふくらむ、1＝縮む）
    const N = 26, Mz = 26, iR = [0.7, 0.86, 0.9, 0.82, 0.62, 0.34, 0], iY = [0.62, 0.2, -0.25, -0.7, -1.08, -1.34, -1.46], cr = (a, f) => { f *= a.length - 1; const i = Math.min(a.length - 2, Math.floor(f)), k = f - i; return lerp(a[i], a[i + 1], k * k * (3 - 2 * k) * 0.35 + k * 0.65); };
    const prof = (f, k) => { const r = cr(iR, f), y = cr(iY, f), sq = lerp(1, f < 0.1 ? 0.86 : 0.56, k), wall = lerp(0.24, 0.42, k) * lerp(0.62, 1, clamp(f * 4)), len = lerp(0, 0.24, k) * f; return [r * sq, y + len, r * sq + wall * (1 - 0.35 * f * f) * (f > 0.75 ? Math.sqrt(Math.max(0, 1 - ((f - 0.75) / 0.25) ** 2)) : 1), y + len * 0.7 - wall * f * f * 0.9]; };
    const surf = (m) => { const g = new THREE.BufferGeometry(), idx = []; for (let i = 0; i < N; i++) for (let j = 0; j < Mz; j++) { const a = i * (Mz + 1) + j, b = a + Mz + 1; idx.push(a, b, a + 1, a + 1, b, b + 1); } g.setAttribute('position', new THREE.BufferAttribute(new Float32Array((N + 1) * (Mz + 1) * 3), 3)); g.setIndex(idx); const o = new THREE.Mesh(g, m); o.position.set(cx, cy, 0); o.castShadow = o.receiveShadow = true; o.frustumCulled = false; s.scene.add(o); return o; };
    const inn = surf(mat(0x8f3038, { side: THREE.DoubleSide, roughness: 0.55 })), outS = surf(mat(0xc7525a, { side: THREE.DoubleSide, roughness: 0.5 }));
    const cg = new THREE.BufferGeometry(), ci = []; for (const q of [0, 1]) for (let i = 0; i < N; i++) { const a = (q * (N + 1) + i) * 2; ci.push(a, a + 1, a + 2, a + 1, a + 3, a + 2); } cg.setAttribute('position', new THREE.BufferAttribute(new Float32Array((N + 1) * 4 * 3), 3)); cg.setIndex(ci); const cutF = new THREE.Mesh(cg, mat(0xf0a3a0, { side: THREE.DoubleSide, roughness: 0.7 })); cutF.position.set(cx, cy, 0.004); cutF.frustumCulled = false; s.scene.add(cutF);
    const shape = k => { for (let i = 0; i <= N; i++) { const [r0, y0, r1, y1] = prof(i / N, k); for (let j = 0; j <= Mz; j++) { const a = PI + j / Mz * PI, n = i * (Mz + 1) + j; inn.geometry.attributes.position.setXYZ(n, Math.cos(a) * r0, y0, Math.sin(a) * r0); outS.geometry.attributes.position.setXYZ(n, Math.cos(a) * r1, y1, Math.sin(a) * r1); } for (const q of [0, 1]) { const n = (q * (N + 1) + i) * 2, d = q ? 1 : -1; cg.attributes.position.setXYZ(n, d * r0, y0, 0); cg.attributes.position.setXYZ(n + 1, d * r1, y1, 0); } } for (const o of [inn, outS, cutF]) { o.geometry.attributes.position.needsUpdate = true; o.geometry.computeVertexNormals(); } };
    // 左心房（右上の小さな部屋）
    const la = new THREE.Mesh(new THREE.SphereGeometry(0.62, 40, 28, PI, PI), mat(0xd98990, { side: THREE.DoubleSide, roughness: 0.55 })); la.position.set(-0.52, 0.78, 0); la.scale.set(1.05, 0.86, 1); la.castShadow = true; s.scene.add(la); const laR = new THREE.Mesh(new THREE.RingGeometry(0.62, 0.71, 50, 1, -PI * 0.36, PI * 1.72), mat(0xf0a3a0, { side: THREE.DoubleSide })); laR.position.set(-0.52, 0.78, 0.006); laR.scale.set(1.05, 0.86, 1); s.scene.add(laR);
    // 大動脈：うすい管。力が強い時に太くなる
    const AP = [[-1.58, 0.05, -0.1], [-1.66, 0.7, -0.1], [-1.6, 1.45, -0.1], [-1.15, 2.05, -0.1], [-0.35, 2.3, -0.1], [0.55, 2.12, -0.1], [1.12, 1.5, -0.1], [1.25, 0.7, -0.1], [1.25, -0.4, -0.1], [1.25, -1.95, -0.1]], curve = new THREE.CatmullRomCurve3(AP.map(p => V(...p))), SG = 90, RS = 20, tg = new THREE.TubeGeometry(curve, SG, 1, RS, false), tp0 = tg.attributes.position.array.slice(), C = Array.from({ length: SG + 1 }, (_, i) => curve.getPointAt(i / SG));
    const ao = new THREE.Mesh(tg, mat(0xe0676a, { transparent: true, opacity: 0.4, depthWrite: false, roughness: 0.35 })); ao.renderOrder = 6; ao.frustumCulled = false; s.scene.add(ao); const RAD = 0.31;
    const setAo = (P, t) => { const p = tg.attributes.position.array; for (let i = 0; i <= SG; i++) { const r = RAD * (1 + 0.42 * (P(i / SG))), c = C[i]; for (let j = 0; j <= RS; j++) { const n = (i * (RS + 1) + j) * 3; p[n] = c.x + (tp0[n] - c.x) * r; p[n + 1] = c.y + (tp0[n + 1] - c.y) * r; p[n + 2] = c.z + (tp0[n + 2] - c.z) * r; } } tg.attributes.position.needsUpdate = true; tg.computeVertexNormals(); };
    // 弁（血液を逆もどりさせないとびら）
    const leaf = (x, y, w, side) => { const g = new THREE.Group(); g.position.set(x, y, 0); s.scene.add(g); const b = add(s, new THREE.BoxGeometry(w, 0.055, 0.42), 0xfff1d8, [side * w / 2, 0, -0.18], g); b.castShadow = false; return g; };
    const a1 = leaf(-1.9, 0.12, 0.3, 1), a2 = leaf(-1.28, 0.12, 0.3, -1), m1 = leaf(-0.98, 0.16, 0.34, 1), m2 = leaf(-0.26, 0.16, 0.34, -1);
    // 流れる血液
    const fA = flow(s, AP, { n: 95, color: 0xd1202b, size: 0.07, speed: 0.1, spread: 0.3 }), fM = flow(s, [[-0.35, 1.05, -0.12], [-0.6, 0.55, -0.12], [-0.72, 0.1, -0.12], [-0.95, -0.6, -0.15], [-1.1, -1.1, -0.15]], { n: 16, color: 0xd1202b, size: 0.075, speed: 0.55, spread: 0.22 }), fE = flow(s, [[-1.0, -1.2, -0.15], [-1.2, -0.6, -0.15], [-1.52, -0.1, -0.12], [-1.62, 0.5, -0.1]], { n: 16, color: 0xd1202b, size: 0.075, speed: 0.7, spread: 0.2 });
    const BN = 70, bl = new THREE.InstancedMesh(new THREE.SphereGeometry(0.07, 12, 9), mat(0xd1202b, { roughness: 0.4 }), BN), bq = Array.from({ length: BN }, () => { const f = 0.05 + rnd() * 0.85, a = PI + rnd() * PI; return [f, a, Math.sqrt(rnd()) * 0.82, rnd() * 6]; }), M4 = new THREE.Matrix4(); bl.frustumCulled = false; s.scene.add(bl);
    // かべをおす力の矢印
    const ar = []; for (const y of [0.65, -0.25, -1.15]) for (const q of [-1, 1]) { const a = arrow(0x1b6f8a, 0.05); s.scene.add(a); ar.push([a, y, q]); }
    // 力の強さのメーター
    const gx = 2.75, G0 = -1.7, GH = 3.3; const tube = new THREE.Mesh(new THREE.CylinderGeometry(0.24, 0.24, GH + 0.35, 30, 1, true), mat(0x9fb9c4, { transparent: true, opacity: 0.35, depthWrite: false, side: THREE.DoubleSide })); tube.position.set(gx, G0 + GH / 2 + 0.17, 0); tube.renderOrder = 7; s.scene.add(tube); add(s, new THREE.CylinderGeometry(0.4, 0.42, 0.16, 34), 0x7d939d, [gx, G0 - 0.08, 0]); const lq = add(s, new THREE.CylinderGeometry(0.18, 0.18, 1, 26), mat(0x1b6f8a, { roughness: 0.3 }), [gx, G0, 0]), LOW = 0.64;
    const mk = (k, c) => { const o = add(s, new THREE.TorusGeometry(0.28, 0.03, 8, 40), new THREE.MeshBasicMaterial({ color: c }), [gx, G0 + GH * k, 0]); o.rotation.x = PI / 2; o.castShadow = false; return o; }; mk(1, 0xd1202b); mk(LOW, 0x2f7fd0);
    const LV = s.label(s.mobile ? '心臓' : '心臓（左心室）', [cx, -2.74, 0.2]), LA = s.label('大動脈', [-0.35, 2.35, 0.1]), LU = s.label('上の血圧', [2.55, G0 + GH, 0.2]), LD = s.label('下の血圧', [2.55, G0 + GH * LOW, 0.2]), LF = s.label('かべをおす力', [1.35, -2.6, 0.2], { pri: 0.5 }), LS = s.label('', [cx, 0.75, 0.3], { acc: true });
    s.label('左心房', [-0.4, 1.4, 0.1]); let kC = 0, oA = 0, oM = 1, P = LOW, last = -1;
    return (t, dt) => {
      const st = s.st, k = s.step; let c, a, m, p; const cyc = f => { const sy = f < 0.38; return [sy ? sm(0.02, 0.32, f) : 1 - sm(0.4, 0.62, f), sy ? sm(0, 0.05, f) : 1 - sm(0.38, 0.42, f), sy ? 1 - sm(0, 0.03, f) : sm(0.44, 0.5, f), sy ? lerp(LOW, 1, sm(0.02, 0.2, f)) - 0.08 * sm(0.24, 0.38, f) : lerp(LOW, 0.92, Math.pow(1 - (f - 0.38) / 0.62, 1.4))]; };
      if (k === 0) { const u = st % 5.5; c = sm(0.3, 2.2, u) * (1 - sm(5, 5.5, u)); a = sm(0.2, 0.5, u) * (1 - sm(5, 5.2, u)); m = 0; p = lerp(LOW, 1, sm(0.3, 1.6, u) * (1 - sm(5, 5.5, u))); } else if (k === 1) { const u = Math.min(st, 60); c = 1 - sm(0.3, 2, u); a = 1 - sm(0, 0.3, u); m = sm(0.4, 0.8, u); p = lerp(1, LOW, sm(0.2, 3.2, u)); } else [c, a, m, p] = cyc((st / 2.6) % 1);
      const e = Math.min(1, dt * 14); kC += (c - kC) * e; oA += (a - oA) * e; oM += (m - oM) * e; P += (p - P) * e; shape(kC); const q = (P - LOW) / (1 - LOW); setAo(u => clamp(q * (1 - 0.25 * u)) - 0.06); 
      a1.rotation.z = oA * 1.35; a2.rotation.z = -oA * 1.35; m1.rotation.z = -oM * 1.25; m2.rotation.z = oM * 1.25; if (oM < 0.05) { m1.rotation.z = 0.1; m2.rotation.z = -0.1; } if (oA < 0.05) { a1.rotation.z = -0.12; a2.rotation.z = 0.12; }
      fA.speed = lerp(0.045, 0.2, oA); fE.on = oA > 0.4; fM.on = oM > 0.4;
      bq.forEach((b, i) => { const [r, y] = prof(b[0], kC), rr = r * b[2], w = 0.04 * Math.sin(t * 2 + b[3]), on = i < BN * lerp(1, 0.42, kC) ? 1 : 0.0001; M4.makeScale(on, on, on); M4.setPosition(cx + Math.cos(b[1]) * rr + w, cy + y * 0.92 + w, Math.sin(b[1]) * rr * 0.8 - 0.03); bl.setMatrixAt(i, M4); }); bl.instanceMatrix.needsUpdate = true;
      const rA = RAD * (1 + 0.42 * q * 0.85), ln = lerp(0.24, 0.62, q); ar.forEach(([o, y, d]) => o.set([1.25 + d * (rA + 0.03), y, 0.05], [1.25 + d * (rA + 0.03 + ln), y, 0.05]));
      lq.scale.y = GH * P; lq.position.y = G0 + GH * P / 2; LS.set(c > 0.5 ? 'ちぢむ' : 'ふくらむ'); LS.at(cx - 0.75, -1.75, 0.3); LS.show = k === 2;
    };
  },
});
