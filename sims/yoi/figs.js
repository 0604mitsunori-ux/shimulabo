// 酔いがさめるまで：解説の3D図解。1枚目＝お酒の通り道（胃・小腸→血液→肝臓）／2枚目＝1時間に分解できる分ずつ減る（計算はページと同じ：量g＝杯×20、時間＝量÷(体重×0.1)）
import { THREE, figure, mat, add } from '../../assets/three/fig3d.js';
import { person } from '../../assets/three/kit3d.js';
const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), PI = Math.PI, lerp = (a, b, k) => a + (b - a) * k;
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), sm = (a, b, x) => { x = clamp((x - a) / (b - a)); return x * x * (3 - 2 * x); };
const rnd = (seed => () => (seed = (seed * 16807) % 2147483647) / 2147483647)(5150);
const path = a => new THREE.CatmullRomCurve3(a.map(p => V(...p)));
// 太さの変わる管（胃・血管など）
function vtube(parent, pts, rad, m, seg = 60, rs = 18) { const c = path(pts), g = new THREE.TubeGeometry(c, seg, 1, rs, false), p = g.attributes.position; for (let i = 0; i <= seg; i++) { const q = c.getPointAt(i / seg), f = i / seg * (rad.length - 1), a = Math.floor(f), r = lerp(rad[a], rad[Math.min(rad.length - 1, a + 1)], f - a); for (let j = 0; j <= rs; j++) { const n = i * (rs + 1) + j; p.setXYZ(n, q.x + (p.getX(n) - q.x) * r, q.y + (p.getY(n) - q.y) * r, q.z + (p.getZ(n) - q.z) * r); } } g.computeVertexNormals(); const o = new THREE.Mesh(g, m); o.castShadow = m.opacity === 1; parent.add(o); o.curve = c; return o; }
function liverGeo() { const g = new THREE.SphereGeometry(1, 44, 30), p = g.attributes.position; for (let i = 0; i < p.count; i++) { let x = p.getX(i), y = p.getY(i), z = p.getZ(i); const k = (x + 1) / 2, h = lerp(1, 0.42, k * k); y = y * h * (y < 0 ? 0.85 : 1) + (y < 0 ? -0.1 * (1 - k) : 0) + 0.18 * k; z *= lerp(1, 0.7, k); p.setXYZ(i, x, y, z); } g.computeVertexNormals(); return g; }

figure('fig3d-1', {
  bg: 0xf0ebe3, size: 5, fov: 30, hemi: 1.75, sunI: 2, swing: 0.12, phMin: -0.2,
  cam: { tgt: [0, 0.3, 0], dist: 10.8, th: 0.12, ph: 0.1 }, auto: 7,
  steps: [
    { b: '①飲む', note: '飲んだお酒は、食道を通って胃に入り、少しずつ小腸へ送られます。', cam: { tgt: [0, 0.3, 0], dist: 10.8, th: 0.12, ph: 0.1 } },
    { b: '②吸収', note: 'アルコールは胃でも少し、大部分は小腸で吸収されます。血液に入って肝臓を通り、全身と脳へ回ります。これが「酔い」です。', cam: { tgt: [0, 0.32, 0], dist: 10.6, th: 0.02, ph: 0.06 }, sec: 9 },
    { b: '③分解', note: '体じゅうを回るアルコールを、肝臓が一定の速さで少しずつ分解します。だから、量が多いほど時間がかかります。', cam: { tgt: [-0.1, 0.4, 0], dist: 9.6, th: -0.1, ph: 0.06 }, sec: 9 },
  ],
  build(s) {
    const skin = mat(0xf2c9a6, { transparent: true, opacity: 0.24, depthWrite: false, roughness: 0.6 }), body = new THREE.Group(); s.scene.add(body);
    const pr = [[1.02, -2.3], [1.14, -1.9], [1.04, -1], [1.06, -0.2], [1.2, 0.7], [1.24, 1.15], [1.06, 1.45], [0.6, 1.66], [0.3, 1.8], [0.26, 2.05]].map(q => new THREE.Vector2(...q)), sp = new THREE.SplineCurve(pr).getPoints(50);
    const torso = new THREE.Mesh(new THREE.LatheGeometry(sp, 48), skin); torso.scale.z = 0.56; torso.renderOrder = 6; const head = new THREE.Mesh(new THREE.SphereGeometry(0.56, 36, 26), skin); head.scale.set(0.9, 1.1, 0.95); head.position.y = 2.42; head.renderOrder = 6; body.add(torso, head);
    for (const q of [-1, 1]) { const a = new THREE.Mesh(new THREE.CapsuleGeometry(0.24, 2.3, 8, 20), skin); a.position.set(q * 1.5, -0.1, 0); a.rotation.z = q * 0.12; a.renderOrder = 6; body.add(a); }
    const mSt = mat(0xe79a8c, { transparent: true, opacity: 0.62, roughness: 0.45 }), mLi = mat(0x9c4335, { roughness: 0.4, emissive: 0xff7a2a, emissiveIntensity: 0 }), mIn = mat(0xe8b79a, { transparent: true, opacity: 0.72, roughness: 0.5 }), mPv = mat(0x7d86c9, { roughness: 0.45 }), mAr = mat(0xd9564c, { roughness: 0.45 });
    const eso = vtube(body, [[0, 2.1, 0.1], [0.02, 1.6, 0], [0.12, 1.12, 0], [0.26, 0.86, 0.05]], [0.1, 0.09, 0.1, 0.12], mSt);
    const sto = vtube(body, [[0.22, 0.98, 0.05], [0.5, 0.82, 0.1], [0.78, 0.45, 0.14], [0.72, 0.02, 0.18], [0.38, -0.22, 0.2], [0.05, -0.16, 0.18]], [0.14, 0.34, 0.36, 0.3, 0.2, 0.1], mSt);
    const ip = [[0.05, -0.16, 0.18], [-0.28, -0.3, 0.1], [-0.2, -0.52, 0.1]]; for (let r = 0; r < 5; r++) { const y = -0.62 - r * 0.24, d = r % 2 ? -1 : 1; for (let i = 0; i <= 4; i++) ip.push([d * lerp(-0.62, 0.62, i / 4), y - i * 0.02, 0.16 + 0.16 * Math.sin(i / 4 * PI)]); }
    const int = vtube(body, ip, [0.1, 0.12, 0.115, 0.115, 0.115, 0.11], mIn, 260, 12);
    const liv = new THREE.Mesh(liverGeo(), mLi); liv.scale.set(0.92, 0.5, 0.42); liv.position.set(-0.36, 0.38, 0.12); liv.castShadow = true; body.add(liv);
    const pv1 = vtube(body, [[0.2, -1.1, 0.42], [-0.02, -0.7, 0.5], [-0.12, -0.25, 0.52], [-0.3, 0.12, 0.44]], [0.05, 0.06, 0.07, 0.07], mPv), pv2 = vtube(body, [[0.6, 0.02, 0.5], [0.3, -0.06, 0.55], [0.02, -0.02, 0.54], [-0.26, 0.14, 0.46]], [0.045, 0.045, 0.05, 0.05], mPv);
    const hv = vtube(body, [[-0.25, 0.72, 0.12], [-0.12, 0.98, 0.18], [0, 1.2, 0.2]], [0.07, 0.07, 0.07], mPv), he = add(s, new THREE.SphereGeometry(0.25, 30, 22), mat(0xc83f48, { roughness: 0.35 }), [0.08, 1.24, 0.16], body); he.scale.set(1, 1.15, 0.85);
    const ar1 = vtube(body, [[0.12, 1.4, 0.16], [0.24, 1.72, 0.14], [0.16, 2.1, 0.2], [0.05, 2.5, 0.2]], [0.06, 0.05, 0.045, 0.03], mAr), ar2 = vtube(body, [[0.26, 1.28, 0.14], [0.8, 1.3, 0.1], [1.38, 1.0, 0.1], [1.52, 0, 0.12], [1.62, -1.1, 0.12]], [0.06, 0.055, 0.05, 0.045, 0.03], mAr), ar3 = vtube(body, [[-0.05, 1.3, 0.14], [-0.8, 1.3, 0.1], [-1.38, 1.0, 0.1], [-1.52, 0, 0.12], [-1.62, -1.1, 0.12]], [0.05, 0.05, 0.05, 0.045, 0.03], mAr);
    // アルコールの粒（黄色）と、分解されたあとの粒（水色）
    const g = new THREE.SphereGeometry(0.05, 12, 9), al = new THREE.MeshBasicMaterial({ color: 0xffb400, depthTest: false }), ok = new THREE.MeshBasicMaterial({ color: 0x3aa0d8, depthTest: false }), M4 = new THREE.Matrix4(), p = V();
    const mk = (n, m) => { const o = new THREE.InstancedMesh(g, m, n); o.frustumCulled = false; o.renderOrder = 20; body.add(o); o.put = (i, q, z) => { M4.makeScale(z, z, z); M4.setPosition(q.x, q.y, q.z); o.setMatrixAt(i, M4); }; return o; };
    const run = (c, n, sp, m = al) => { const o = mk(n, m), r = Array.from({ length: n }, () => [rnd() * 0.05 - 0.025, rnd() * 0.05 - 0.025]); o.go = (t, on) => { o.visible = on > 0.02; if (!o.visible) return; for (let i = 0; i < n; i++) { const u = (i / n + t * sp) % 1; c.getPointAt(u, p); p.x += r[i][0]; p.y += r[i][1]; o.put(i, p, on * clamp(Math.min(u, 1 - u) * 12)); } o.instanceMatrix.needsUpdate = true; }; return o; };
    const r0 = run(eso.curve, 9, 0.55), r1 = run(pv1.curve, 9, 0.3), r2 = run(pv2.curve, 3, 0.3), r3 = run(hv.curve, 4, 0.6), r4 = run(ar1.curve, 6, 0.4), r5 = run(ar2.curve, 8, 0.24), r6 = run(ar3.curve, 8, 0.24), rIn = run(int.curve, 46, 0.03);
    const SN = 40, inSt = mk(SN, al), sq = Array.from({ length: SN }, () => [0.12 + rnd() * 0.8, (rnd() - 0.5) * 0.4, (rnd() - 0.5) * 0.4, rnd() * 6]);
    const BN = 90, inB = mk(BN, al), bq = Array.from({ length: BN }, (_, i) => { const hd = i % 9 === 0; for (;;) { const x = (rnd() - 0.5) * 2.2, y = hd ? 2.05 + rnd() * 0.8 : -2.1 + rnd() * 3.5, z = (rnd() - 0.5) * 0.7; if (hd ? x * x + (y - 2.42) ** 2 < 0.2 : Math.abs(x) < 0.95) return [x, y, z, rnd() * 6]; } });
    const DN = 14, out = mk(DN, ok), dq = Array.from({ length: DN }, (_, i) => [i / DN, rnd() * 6.28, 0.7 + rnd() * 0.5]);
    const L1 = s.label('胃', [1.0, 0.4, 0.3]), L2 = s.label('小腸', [0.8, -1.3, 0.3]), L3 = s.label('肝臓', [-1.0, 0.62, 0.3], { acc: true }), L4 = s.label('全身へ', [1.55, 0.35, 0.2]), L5 = s.label('脳へ', [0.55, 2.2, 0.2]), L6 = s.label('お酒', [0.5, 1.75, 0.2]), L7 = s.label('水と二酸化炭素に', [-0.95, 1.2, 0.4]);
    let lvS = 0, lvB = 0, lvI = 0;
    return (t, dt) => {
      const k = s.step, st = s.st, e = Math.min(1, dt * 1.6); lvS += ((k === 0 ? sm(0.8, 4, st) : k === 1 ? 0.35 : 0) - lvS) * e; lvI += ((k === 0 ? sm(3, 6, st) * 0.6 : k === 1 ? 1 : 0) - lvI) * e; lvB += ((k === 0 ? 0 : k === 1 ? sm(1.5, 7, st) : lerp(1, 0.45, sm(0.5, 9, st))) - lvB) * Math.min(1, dt * 2.5);
      r0.go(t, k === 0 ? 1 : 0); rIn.go(t, lvI); const a = k === 1 ? 1 : 0; r1.go(t, a); r2.go(t, a); r3.go(t, k > 0 ? 1 : 0); r4.go(t, k > 0 ? 1 : 0); r5.go(t, k > 0 ? 1 : 0); r6.go(t, k > 0 ? 1 : 0);
      sq.forEach((q, i) => { sto.curve.getPointAt(q[0], p); const w = q[0] > 0.75 ? 0.35 : 1; p.x += q[1] * w + 0.03 * Math.sin(t * 2 + q[3]); p.y += q[2] * w + 0.03 * Math.cos(t * 1.7 + q[3]); inSt.put(i, p, i / SN < lvS ? 1 : 0.0001); }); inSt.instanceMatrix.needsUpdate = true;
      bq.forEach((q, i) => { p.set(q[0] + 0.08 * Math.sin(t * 0.8 + q[3]), q[1] + 0.08 * Math.cos(t * 0.7 + q[3]), q[2]); inB.put(i, p, 0.75 * clamp(lvB * BN - i)+ 0.0001); }); inB.instanceMatrix.needsUpdate = true;
      dq.forEach((q, i) => { const u = (q[0] + t * 0.16) % 1; p.set(-0.5 + Math.cos(q[1]) * 0.35 * (1 - u) - u * q[2] * 1.35, 0.42 + Math.sin(q[1]) * 0.14 + u * 0.75, 0.5); out.put(i, p, (k === 2 ? 1.1 : 0.0001) * clamp(Math.min(u * 7, (1 - u) * 4))); }); out.instanceMatrix.needsUpdate = true;
      mLi.emissiveIntensity = k === 2 ? 0.13 + 0.13 * Math.sin(t * 4) : 0; const b = 1 + 0.08 * Math.max(0, Math.sin(t * 6)); he.scale.set(b, 1.15 * b, 0.85 * b);
      L6.show = k === 0; L4.show = L5.show = k === 1; L7.show = k === 2; L1.show = L2.show = k < 2; L3.set(k === 2 ? '肝臓：一定の速さ' : '肝臓');
    };
  },
});

figure('fig3d-2', {
  bg: 0x1d2b38, size: 5, fov: 30, hemi: 1.5, sunI: 2.5, swing: 0.1, phMin: 0,
  cam: { tgt: [0, 1.35, 0], dist: 10, th: 0.2, ph: 0.2 },
  ctl: [{ id: 'c', label: 'ビール（中ジョッキ500ml）', min: 1, max: 6, step: 1, val: 3, fmt: v => v + '杯' }, { id: 'w', label: '体重', min: 40, max: 100, step: 5, val: 60, fmt: v => v + 'kg' }],
  build(s) {
    const top = add(s, new THREE.CylinderGeometry(4, 4.1, 0.25, 80), 0x2c4152, [0, -0.125, 0]); top.castShadow = false; const K = 1 / 42;            // 42g＝高さ1
    // ジョッキ（左）
    const mug = () => { const g = new THREE.Group(); const b = add(s, new THREE.CylinderGeometry(0.27, 0.25, 0.62, 28), mat(0xf2a91c, { roughness: 0.25, emissive: 0x7a4a00, emissiveIntensity: 0.35 }), [0, 0.33, 0], g); add(s, new THREE.CylinderGeometry(0.285, 0.275, 0.16, 28), 0xfffaf0, [0, 0.7, 0], g); const h = add(s, new THREE.TorusGeometry(0.17, 0.045, 12, 26), mat(0xdfeaf0, { roughness: 0.15 }), [-0.33, 0.36, 0], g); b.castShadow = true; return g; };
    const mugs = Array.from({ length: 6 }, (_, i) => { const m = mug(); m.position.set(-2.75 + (i % 2) * 0.78, 0, 0.95 - Math.floor(i / 2) * 0.85); s.scene.add(m); return m; });
    // 体の中のアルコール：1段＝1時間に分解できる量
    const MAX = 32, cyl = new THREE.CylinderGeometry(0.78, 0.78, 1, 46), slabs = Array.from({ length: MAX }, (_, i) => add(s, cyl, mat(i % 2 ? 0xf0a21a : 0xffc24a, { roughness: 0.35, emissive: 0x6a3d00, emissiveIntensity: 0.25 })));
    const glass = new THREE.Mesh(new THREE.CylinderGeometry(0.92, 0.92, 3.1, 48, 1, true), mat(0xcfe6f2, { transparent: true, opacity: 0.16, side: THREE.DoubleSide, depthWrite: false, roughness: 0.1 })); glass.position.y = 1.55; glass.renderOrder = 5; s.scene.add(glass);
    const rimT = add(s, new THREE.TorusGeometry(0.92, 0.035, 10, 60), 0xdfeef6, [0, 3.1, 0]); rimT.rotation.x = PI / 2;
    // 人と肝臓（右）
    const P = person({ h: 2.5, shirt: 0x6fa8c7 }); P.position.set(2.75, 0, -0.6); P.rotation.y = -0.35; s.scene.add(P);
    const lm = mat(0xa8483a, { roughness: 0.4, emissive: 0xff7a2a, emissiveIntensity: 0 }), liv = new THREE.Mesh(liverGeo(), lm); liv.scale.set(0.72, 0.42, 0.36); liv.position.set(1.95, 0.75, 0.75); liv.castShadow = true; s.scene.add(liv);
    const L0 = s.label('', [0, 3.45, 0], { acc: true, pri: 3 }), L1 = s.label('肝臓', [1.95, 1.15, 0.8]), L2 = s.label('', [-2.35, 1.05, 0]), L3 = s.label('1段＝1時間ぶん', [0, -0.1, 0.95], { pri: 1 });
    let T = -1.2, n = 0, hours = 0, sl = 0, sw = 1; const set = () => { const g = s.v.c * 20, r = s.v.w * 0.1; hours = g / r; n = Math.ceil(hours - 1e-9); sl = r * K; T = -1.2; L2.set('アルコール ' + g + 'g'); }; s.onCtl = set; set();
    return (t, dt) => {
      const step = clamp(8 / n, 0.26, 0.8); T += dt / step; const done = Math.min(hours, Math.max(0, T)); if (T > n + 3.2 / step) T = -1.2 / step; const gone = Math.floor(Math.max(0, T));
      mugs.forEach((m, i) => { const w = i < s.v.c ? 1 : 0; const z = m.scale.x + (w - m.scale.x) * Math.min(1, dt * 9); m.scale.setScalar(Math.max(0.0001, z)); });
      const wd = lerp(0.82, 1.32, (s.v.w - 40) / 60); sw += (wd - sw) * Math.min(1, dt * 7); P.scale.set(sw, 1, sw);
      let act = 0; slabs.forEach((o, i) => { const h = Math.min(1, hours - i) * sl; if (i >= n || h <= 0) { o.visible = false; return; } const q = n - 1 - i; const f = clamp(T - q), y = i * sl + h / 2; o.visible = q >= gone && f < 1; if (!o.visible) return; if (f > 0) { act = Math.sin(f * PI); const x = lerp(0, 1.95, sm(0, 1, f)), zz = lerp(0, 0.75, sm(0, 1, f)); o.position.set(x, lerp(y, 0.78, sm(0.3, 1, f)) + Math.sin(f * PI) * (3.3 - y) * 0.75, zz); const c = lerp(1, 0.12, sm(0.45, 1, f)); o.scale.set(c, h * 0.93, c); } else { o.position.set(0, y, 0); o.scale.set(1, h * 0.93, 1); } });
      lm.emissiveIntensity = 0.06 + 0.3 * act; L0.set(T >= n ? '約' + hours.toFixed(1) + '時間で0に' : done > 0.05 ? Math.floor(done) + '時間後' : '飲んだあと');
    };
  },
});
