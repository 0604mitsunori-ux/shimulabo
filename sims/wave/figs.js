// 波の干渉：解説の3D図解。1枚目＝水は進まず上下するだけ・2つの波が重なると大きくゆれる所とゆれない所ができる／2枚目＝2つの波源からの道のりの差で、強め合うか打ち消し合うかが決まる
import { THREE, figure, mat, add } from '../../assets/three/fig3d.js';
const PI = Math.PI, clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), lerp = (a, b, k) => a + (b - a) * k, sm = (a, b, x) => { x = clamp((x - a) / (b - a)); return x * x * (3 - 2 * x); };
const buoy = (s, c = 0xe2492f) => { const g = new THREE.Group(); s.scene.add(g); add(s, new THREE.SphereGeometry(0.17, 28, 18), c, [0, 0.05, 0], g); add(s, new THREE.CylinderGeometry(0.176, 0.176, 0.055, 32), 0xffffff, [0, 0.05, 0], g); add(s, new THREE.CylinderGeometry(0.03, 0.045, 0.22, 12), 0xffffff, [0, 0.3, 0], g); add(s, new THREE.SphereGeometry(0.05, 14, 10), c, [0, 0.43, 0], g); return g; };
// ---- 1枚目：水面 ----
figure('fig3d-1', {
  bg: 0xcfe4ee, size: 6, fov: 32, hemi: 1.35, sunI: 2.5, swing: 0.12, phMin: 0.1,
  cam: { tgt: [0, -0.15, 0.1], dist: 8.6, th: 0.25, ph: 0.62 }, auto: 8,
  steps: [
    { b: '波源が1つ', note: '波の形は、輪になって外へ広がっていきます。でも、うきは遠くへ流されません。水は、その場でゆれているだけです。', cam: { tgt: [0, -0.15, 0.1], dist: 8.6, th: 0.25, ph: 0.62 } },
    { b: '波源が2つ', note: '2つの波が重なります。赤いうきの所は、山と山がいっしょに来て大きく上下。黒いうきの所は、山と谷がいっしょに来て、ほとんど動きません。', cam: { tgt: [0, -0.15, 0.1], dist: 8.6, th: 0.25, ph: 0.62 } },
    { b: 'しま模様', note: '大きくゆれる所（白い線）と、ほとんどゆれない所（黒い線）は、いつも同じ場所にならびます。これが干渉のしま模様です。', cam: { tgt: [0, -0.2, 0.1], dist: 8.8, th: 0.12, ph: 1.05 } },
  ],
  build(s) {
    const S = s.scene, W = 7.0, H = 4.5, NX = 110, NZ = 72, LAM = 0.82, K = 2 * PI / LAM, OM = 4.6, D = 0.98, Z0 = -1.55, C0 = 0.62; const g = new THREE.PlaneGeometry(W, H, NX, NZ).rotateX(-PI / 2), P = g.attributes.position, Nn = g.attributes.normal, col = new Float32Array(P.count * 3); g.setAttribute('color', new THREE.BufferAttribute(col, 3)); const water = new THREE.Mesh(g, mat(0xffffff, { vertexColors: true, roughness: 0.22, metalness: 0.05 })); water.receiveShadow = true; water.frustumCulled = false; S.add(water);
    // 水そうのふち
    const box = add(s, new THREE.BoxGeometry(W, 0.7, H), 0x2d86ad, [0, -0.72, 0]); box.castShadow = false; for (const [w, d, x, z] of [[W + 0.3, 0.13, 0, H / 2 + 0.07], [W + 0.3, 0.13, 0, -H / 2 - 0.07], [0.13, H + 0.2, W / 2 + 0.07, 0], [0.13, H + 0.2, -W / 2 - 0.07, 0]]) add(s, new THREE.BoxGeometry(w, 1.14, d), 0xf2f5f6, [x, -0.52, z]);
    const src = [-1, 1].map(d => { const q = new THREE.Group(); S.add(q); add(s, new THREE.SphereGeometry(0.13, 24, 16), 0xf2a71b, [0, 0, 0], q); add(s, new THREE.CylinderGeometry(0.028, 0.028, 0.9, 12), 0x8d99a1, [0, 0.5, 0], q); return q; }), LD = new THREE.Color(0x0d4f78), LM = new THREE.Color(0x3a9cc6), LH = new THREE.Color(0xe9fbff), c = new THREE.Color();
    const amp = r => 0.155 / Math.sqrt(1 + 0.55 * r) * sm(0, 0.35, r + 0.12); let two = 0, tt = 0, xs = 0;
    const hgt = (x, z, o) => { let y = 0, gx = 0, gz = 0; for (let j = 0; j < 2; j++) { const a = j ? two : 1; if (a < 0.01) continue; const dx = x - (j ? 1 : -1) * xs, dz = z - Z0, r = Math.hypot(dx, dz) + 1e-4, A = amp(r) * a, ph = K * r - OM * tt; y += A * Math.sin(ph); const q = A * K * Math.cos(ph) / r; gx += q * dx; gz += q * dz; } o[0] = y; o[1] = gx; o[2] = gz; return o; }, o = [0, 0, 0];
    // うき：強め合う点（まん中の線上）と、打ち消し合う点（道のりの差＝半波長）
    const hyp = (m, z) => { const a = m * LAM / 2, b2 = C0 * C0 - a * a, q = z - Z0; return a * Math.sqrt(1 + q * q / b2); }, b0 = buoy(s), b1 = buoy(s, 0x2a3138), b2 = buoy(s, 0xe2492f), ZP = 0.75, XN = hyp(0.5, ZP);
    // しまの線
    const tubes = new THREE.Group(); S.add(tubes); for (let m = -1; m <= 1; m += 0.5) { const cons = Math.abs(m % 1) < 0.01, pt = []; for (let i = 0; i <= 40; i++) { const z = lerp(Z0 + 0.12, H / 2 - 0.05, i / 40), x = hyp(Math.abs(m), z) * Math.sign(m || 1) * (m === 0 ? 0 : 1); if (Math.abs(x) < W / 2 - 0.05) pt.push(new THREE.Vector3(x, 0.2, z)); } if (pt.length < 4) continue; const t = new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pt), 60, 0.028, 8), new THREE.MeshBasicMaterial({ color: cons ? 0xffffff : 0x18222b, transparent: true, opacity: 0 })); t.renderOrder = 5; tubes.add(t); }
    const L0 = s.label('波の形は外へ進む', [1.9, 0.35, -0.7]), L1 = s.label('うきは進まない', [0, 0, 0], { acc: true }), L2 = s.label('大きくゆれる', [0, 0, 0], { acc: true }), L3 = s.label('ほとんどゆれない', [0, 0, 0]), LS = s.label('波源', [0, 1.05, Z0]);
    return (t, dt) => {
      tt = t; const k = s.step; two += ((k > 0 ? 1 : 0) - two) * Math.min(1, dt * 2.2); xs = C0 * sm(0, 1, two); src.forEach((q, j) => { q.visible = j === 0 || two > 0.03; q.position.set((j ? 1 : -1) * xs, 0.09 * Math.sin(-OM * tt), Z0); });
      const nr = Nn.array, pr = P.array; for (let i = 0; i < pr.length; i += 3) { hgt(pr[i], pr[i + 2], o); pr[i + 1] = o[0]; const n = 1 / Math.sqrt(1 + o[1] * o[1] + o[2] * o[2]); nr[i] = -o[1] * n; nr[i + 1] = n; nr[i + 2] = -o[2] * n; const h = clamp(o[0] / 0.2 * 0.5 + 0.5); h > 0.5 ? c.copy(LM).lerp(LH, (h - 0.5) * 1.7) : c.copy(LD).lerp(LM, h * 2); col[i] = c.r; col[i + 1] = c.g; col[i + 2] = c.b; } P.needsUpdate = Nn.needsUpdate = g.attributes.color.needsUpdate = true;
      const fl = (b, x, z, a) => { hgt(x, z, o); b.position.set(x, o[0], z); b.rotation.set(o[2] * 0.35, 0, -o[1] * 0.35); b.visible = a; }; fl(b0, 0, ZP, true); fl(b1, XN, ZP, k > 0); fl(b2, -1.9, 0.35, k === 0); tubes.children.forEach(m => { m.material.opacity += ((k === 2 ? 0.95 : 0) - m.material.opacity) * Math.min(1, dt * 3); m.visible = m.material.opacity > 0.02; });
      L0.show = k === 0; L1.show = k === 0; L1.at(0, 0.62, ZP); L2.show = L3.show = k > 0; L2.at(-0.62, k === 2 ? 0.35 : 0.62, ZP); L3.at(XN + (s.mobile && k === 2 ? 1.4 : 0.8), k === 2 ? 0.3 : 0.66, ZP + 0.12); LS.at(-xs, 1.05, Z0); LS.show = k < 2;
    };
  },
});

// ---- 2枚目：道のりの差 ----
figure('fig3d-2', {
  bg: 0xf0f2ea, size: 5, fov: 32, hemi: 1.7, sunI: 2.0, swing: 0.08, phMin: 0.05,
  cam: { tgt: [-0.2, 0.08, 0.2], dist: 7.5, th: 0.08, ph: 0.6 }, auto: 8,
  steps: [
    { b: '差が0', note: '2つの波源から同じ道のりの点です。青い波の山と、オレンジの波の山が、いつもいっしょに着くので、強め合って大きくゆれます。' },
    { b: '差が半波長', note: '片方の道のりが、波半分だけ長い点です。山が着くとき、もう片方は谷。足すとゼロになり、打ち消し合ってゆれません。' },
    { b: '差が1波長', note: '片方の道のりが、波ちょうど1つ分だけ長い点です。1つおくれた山がいっしょに着くので、また強め合います。' },
  ],
  build(s) {
    const S = s.scene, LAM = 0.9, K = 2 * PI / LAM, C = 1.2, SX = -2.65, PX = 1.95, DX = PX - SX, A = 0.27, fl = add(s, new THREE.BoxGeometry(7.0, 0.14, 4.7), 0xd3e3ea, [-0.2, -0.42, 0.25]); fl.castShadow = false;
    const zOf = d => { const a = d * LAM / 2; return a * Math.sqrt(1 + DX * DX / (C * C - a * a)); }, N = 130, CO = [0x2b6fb5, 0xef8a1d];
    const src = [-1, 1].map((d, j) => { const g = new THREE.Group(); g.position.set(SX, 0, d * C); S.add(g); add(s, new THREE.CylinderGeometry(0.2, 0.24, 0.34, 32), 0x7c8a94, [0, -0.2, 0], g); const b = add(s, new THREE.SphereGeometry(0.15, 26, 18), CO[j], [0, 0, 0], g); return { g, b }; });
    const wv = CO.map(c => { const g = new THREE.BufferGeometry(), p = new Float32Array((N + 1) * 6), ix = []; for (let i = 0; i < N; i++) { const a = i * 2; ix.push(a, a + 1, a + 2, a + 1, a + 3, a + 2); } g.setAttribute('position', new THREE.BufferAttribute(p, 3)); g.setIndex(ix); const f = new THREE.Mesh(g, new THREE.MeshBasicMaterial({ color: c, transparent: true, opacity: 0.3, side: THREE.DoubleSide, depthWrite: false })); f.frustumCulled = false; S.add(f); const g2 = new THREE.BufferGeometry(), p2 = new Float32Array((N + 1) * 12), i2 = []; for (let i = 0; i < N; i++) for (let q = 0; q < 4; q++) { const a = i * 4 + q, b = i * 4 + (q + 1) % 4; i2.push(a, b, a + 4, b, b + 4, a + 4); } g2.setAttribute('position', new THREE.BufferAttribute(p2, 3)); g2.setIndex(i2); const l = new THREE.Mesh(g2, new THREE.MeshBasicMaterial({ color: c, side: THREE.DoubleSide })); l.frustumCulled = false; S.add(l); return { g, p, g2, p2 }; });
    // 道のりの棒（同じ長さの分＝灰色、長い分＝赤）
    const rod = (c, r) => { const m = add(s, new THREE.CylinderGeometry(r, r, 1, 14), new THREE.MeshBasicMaterial({ color: c })); m.castShadow = false; return m; }, r1 = rod(0x8a969e, 0.026), r2 = rod(0x8a969e, 0.026), rx = rod(0xd6352b, 0.075), up = new THREE.Vector3(0, 1, 0), v = new THREE.Vector3(), a = new THREE.Vector3(), b = new THREE.Vector3(), setR = (m, x0, z0, x1, z1) => { a.set(x0, -0.31, z0); b.set(x1, -0.31, z1); v.subVectors(b, a); const L = v.length(); m.visible = L > 0.02; m.position.copy(a).addScaledVector(v, 0.5); m.scale.y = Math.max(0.001, L); if (L > 0.001) m.quaternion.setFromUnitVectors(up, v.normalize()); };
    // 重なる点：ものさしと、うき
    const pt = new THREE.Group(); S.add(pt); add(s, new THREE.CylinderGeometry(0.022, 0.022, 1.75, 12), 0x59656d, [0, 0.35, 0], pt); add(s, new THREE.CylinderGeometry(0.26, 0.3, 0.1, 32), 0x59656d, [0, -0.33, 0], pt); const rng = new THREE.Mesh(new THREE.CapsuleGeometry(0.2, 1, 8, 24), mat(0xd6352b, { transparent: true, opacity: 0.2, depthWrite: false })); rng.renderOrder = 6; pt.add(rng); const ball = add(s, new THREE.SphereGeometry(0.17, 30, 20), 0xd6352b, [0, 0, 0], pt);
    const L0 = s.label('', [0, 0, 0], { acc: true, pri: 2 }), L1 = s.label('', [0, 0, 0], { pri: 1 }), L2 = s.label('波源1', [SX, 0.22, -C]), L3 = s.label('波源2', [SX, 0.22, C]); let d = 0;
    return (t, dt) => {
      const k = s.step, g = [0, 0.5, 1][k]; d += (g - d) * Math.min(1, dt * 2.6); if (Math.abs(g - d) < 0.002) d = g; const PZ = zOf(d), om = 3.4 * t; pt.position.set(PX, 0, PZ);
      let sum = 0; [-1, 1].forEach((e, j) => { const zs = e * C, r = Math.hypot(DX, PZ - zs), ux = DX / r, uz = (PZ - zs) / r, w = wv[j]; for (let i = 0; i <= N; i++) { const q = r * i / N, y = A * Math.sin(K * q - om + 0) * sm(0, 0.18, q), x = SX + ux * q, z = zs + uz * q; w.p.set([x, 0, z, x, y, z], i * 6); const h = 0.026, nx = -uz * h, nz = ux * h; w.p2.set([x + nx, y, z + nz, x, y + h, z, x - nx, y, z - nz, x, y - h, z], i * 12); } w.g.attributes.position.needsUpdate = w.g2.attributes.position.needsUpdate = true; sum += A * Math.sin(K * r - om); src[j].b.position.y = -A * 0.6 * Math.sin(om); });
      const R1 = Math.hypot(DX, PZ + C), R2 = Math.hypot(DX, PZ - C), df = R1 - R2, f = df / R1; setR(rx, SX, -C, lerp(SX, PX, f), lerp(-C, PZ, f)); setR(r1, lerp(SX, PX, f), lerp(-C, PZ, f), PX, PZ); setR(r2, SX, C, PX, PZ);
      ball.position.y = sum; const am = 2 * A * Math.abs(Math.cos(K * df / 2)); rng.scale.set(1, 1, 1); rng.geometry.userData.h = am; rng.scale.y = Math.max(0.36, (2 * am + 0.4) / 1.4);
      const near = Math.abs(d - g) < 0.05; L0.set(k === 1 ? '打ち消し合う' : '強め合う'); L0.show = near; L0.at(PX + 0.1, k === 1 ? 0.62 : 1.05, PZ); L1.show = k > 0 && near; L1.set(k === 1 ? '長い分＝半波長' : '長い分＝1波長'); L1.at(lerp(SX, PX, f / 2) + 0.25, -0.2, lerp(-C, PZ, f / 2) - 0.75);
    };
  },
});
