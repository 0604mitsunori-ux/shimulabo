// 風とゴム：解説の3D図解。2枚目＝ゴムを長くのばすほど、もどる力が大きく、車は遠くまで進む／1枚目＝風は「ほ」に当たって、車をおす
// 進むきょりは本文の早見表と同じ：ゴム1本 5cm→90cm・10cm→2m55cm・15cm→4m68cm、風 弱→2m10cm・強→4m89cm。場面の 1 = 約95cm（車とゴムは大きくかく）
import { THREE, figure, mat, add } from '../../assets/three/fig3d.js';
import { arrow } from '../../assets/three/anim3d.js';
import { rbox } from '../../assets/three/kit3d.js';
const PI = Math.PI, clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), lerp = (a, b, k) => a + (b - a) * k, sm = (a, b, x) => { x = clamp((x - a) / (b - a)); return x * x * (3 - 2 * x); };
const rnd = (seed => () => (seed = (seed * 16807) % 2147483647) / 2147483647)(303), RED = 0xd6352b, SC = 1 / 0.95, X0 = -2.0;
const txt = m => m >= 1 ? Math.floor(m + 1e-6) + 'm' + String(Math.round((m % 1) * 100)).padStart(2, '0') + 'cm' : Math.round(m * 100) + 'cm';
const buggy = (s, col, sail) => { const g = new THREE.Group(); s.scene.add(g); add(s, rbox(0.86, 0.13, 0.5, 0.05), col, [0, 0.25, 0], g); add(s, rbox(0.4, 0.13, 0.36, 0.05), 0xf6f3ea, [0.12, 0.37, 0], g); const w = []; for (const x of [-0.27, 0.27]) for (const z of [-0.31, 0.31]) { const k = new THREE.Group(); k.position.set(x, 0.17, z); g.add(k); const a = add(s, new THREE.CylinderGeometry(0.17, 0.17, 0.1, 32), 0x2b333a, [0, 0, 0], k); a.rotation.x = PI / 2; const b = add(s, new THREE.CylinderGeometry(0.1, 0.1, 0.112, 24), 0xf2b632, [0, 0, 0], k); b.rotation.x = PI / 2; for (let i = 0; i < 2; i++) { const p = add(s, new THREE.BoxGeometry(0.19, 0.035, 0.118), 0x8a5a16, [0, 0, 0], k); p.rotation.z = i * PI / 2; p.castShadow = false; } w.push(k); } g.userData.w = w; if (sail) { add(s, new THREE.CylinderGeometry(0.025, 0.025, 1.15, 14), 0x9a7452, [-0.02, 0.88, 0], g); const n = 14, sg = new THREE.PlaneGeometry(0.86, 0.86, n, n).rotateY(PI / 2), m = add(s, sg, mat(0xfdf6e6, { side: THREE.DoubleSide, roughness: 0.8 }), [0.0, 0.98, 0], g); g.userData.p0 = sg.attributes.position.array.slice(); g.userData.sail = m; } return g; };
// ゆか・スタートの線・メジャー（1mごと）
const floor = s => { const f = add(s, rbox(8.6, 0.14, 2.7, 0.05), 0xd9b98a, [-0.1, -0.07, 0]); f.castShadow = false; for (let i = 0; i < 4; i++) add(s, new THREE.BoxGeometry(8.5, 0.004, 0.012), 0xc39f6c, [-0.1, 0.003, -0.95 + i * 0.6]).castShadow = false; add(s, new THREE.BoxGeometry(0.05, 0.012, 1.7), 0xd6352b, [X0, 0.006, -0.1]).castShadow = false; add(s, new THREE.BoxGeometry(5 * SC, 0.014, 0.24), 0xfff6cf, [X0 + 2.5 * SC, 0.008, 1.0]).castShadow = false; for (let i = 0; i <= 50; i++) add(s, new THREE.BoxGeometry(0.014, 0.018, i % 10 ? 0.09 : 0.24), 0x55636c, [X0 + i / 10 * SC, 0.01, i % 10 ? 0.93 : 1.0]).castShadow = false; for (let i = 1; i <= 5; i++) s.label(i + 'm', [X0 + i * SC, -0.28, 1.3], { pri: -1 }); };
const flag = (s, c) => { const g = new THREE.Group(); s.scene.add(g); add(s, new THREE.CylinderGeometry(0.018, 0.018, 0.72, 10), 0x6d7b85, [0, 0.36, 0], g); const f = add(s, new THREE.BoxGeometry(0.3, 0.19, 0.02), c, [0.15, 0.61, 0], g); f.castShadow = false; g.visible = false; return g; };
// まさつで止まるまでの動き：きょり d を、時間とともにおそくなりながら進む
const roll = (u, d) => d * (1 - (1 - clamp(u)) ** 2);
const CAM = { tgt: [-0.35, 0.42, 0.1], dist: 8.3, th: -0.1, ph: 0.32 };
figure('fig3d-2', {
  bg: 0xe6eff2, size: 5, fov: 32, hemi: 1.6, sunI: 2.1, swing: 0.07, phMin: 0, cam: CAM, auto: 8,
  steps: [5, 10, 15].map((L, i) => ({ b: L + 'cm のばす', note: ['ゴムを5cmのばして、手をはなします。もどろうとする力は小さく、車は90cmくらいで止まります。', 'ゴムを10cmのばすと、もとにもどろうとする力が大きくなります。車は2m55cmくらい進みます。', '15cmのばすと、力はもっと大きくなり、車は4m68cmくらい進みます。長くのばすほど、車は遠くまで進みます。'][i] })),
  build(s) {
    floor(s); const S = s.scene, car = buggy(s, 0x3f8fc0), DS = [0.9, 2.55, 4.68], LS = [5, 10, 15], fl = [0xf2b632, 0xe88a1a, 0xd6352b].map(c => flag(s, c));
    // 発しゃ台：2本の柱にゴムをかける
    add(s, rbox(0.3, 0.12, 1.5, 0.04), 0x9a7452, [X0 + 0.52, 0.06, -0.1]).visible = false; const PZ = 0.55; for (const z of [-PZ, PZ]) { add(s, new THREE.CylinderGeometry(0.05, 0.06, 0.62, 20), 0x7c5a3c, [X0 + 0.5, 0.31, z]); add(s, new THREE.SphereGeometry(0.075, 18, 12), 0xd6352b, [X0 + 0.5, 0.63, z]); }
    const bm = mat(0xc9702c, { roughness: 0.5 }), bd = [0, 1].map(() => { const m = add(s, new THREE.CylinderGeometry(1, 1, 1, 14), bm); return m; }), hk = add(s, new THREE.CylinderGeometry(0.035, 0.035, 0.24, 14), 0x4d5963, [0.36, 0.44, 0], car), up = new THREE.Vector3(0, 1, 0), v = new THREE.Vector3(), a = new THREE.Vector3(), b = new THREE.Vector3(); hk.castShadow = true;
    const ar = arrow(RED, 0.06); S.add(ar); const hd = new THREE.Group(); S.add(hd); const sk = 0xf0c39d; add(s, rbox(0.3, 0.2, 0.36, 0.08), sk, [-0.2, 0.3, 0], hd); for (let i = 0; i < 4; i++) { const f = add(s, new THREE.CapsuleGeometry(0.043, 0.2, 5, 12), sk, [0.0, 0.36, -0.13 + i * 0.087], hd); f.rotation.z = PI / 2 - 0.25; } const am = add(s, new THREE.CylinderGeometry(0.11, 0.15, 0.6, 24), 0x2f8f9d, [-0.62, 0.36, 0], hd); am.rotation.z = PI / 2 - 0.12;
    const L0 = s.label('', [0, 0, 0], { acc: true, pri: 3 }), L1 = s.label('', [0, 0, 0], { acc: true, pri: 2 }), LF = DS.map((d, i) => s.label(LS[i] + 'cm：' + txt(d), [X0 + d * SC, 0.82, -0.75], { pri: 1 }));
    let rec = 0;
    return (t, dt) => {
      const k = s.step, T = s.st % 9, d = DS[k], D = d * SC, str = LS[k] * 0.062, pull = sm(0.3, 1.5, T), rel = T > 2.6, dur = 0.75 * Math.sqrt(d / 0.9) * 1.25, u = (T - 2.6) / dur;
      // 車の前がスタートの線。はなすとゴムがもどり、そのあと転がって止まる
      const back = rel ? 0 : str * pull, x = X0 - 0.45 + (rel ? roll(u, D + str) - str : -back); car.position.set(x, 0, -0.1); car.userData.w.forEach(w => { w.rotation.z = -x / 0.17; });
      const hx = rel ? Math.min(x + 0.36, X0 + 0.5) : x + 0.36, held = x + 0.36 < X0 + 0.5, bx = held ? x + 0.36 : X0 + 0.5 + (rel ? 0.1 * Math.exp(-(T - 2.6) * 2.2) * Math.sin((T - 2.6) * 22) : 0), r = held ? 0.045 * Math.sqrt(0.62 / (0.5 + Math.hypot(X0 + 0.5 - bx, PZ))) : 0.045; bd.forEach((m, i) => { a.set(X0 + 0.5, 0.47, (i ? 1 : -1) * PZ); b.set(bx, 0.47, -0.1 * (held ? 1 : 0)); v.subVectors(b, a); const L = v.length(); m.position.copy(a).addScaledVector(v, 0.5); m.scale.set(r, L, r); m.quaternion.setFromUnitVectors(up, v.normalize()); });
      const F = [0.42, 0.78, 1.15][k] * pull; ar.visible = !rel && pull > 0.1; ar.set([x + 0.42, 0.95, -0.1], [x + 0.42 + F, 0.95, -0.1]); L0.show = !rel && pull > 0.5; L0.set(['もどる力：小', 'もどる力：中', 'もどる力：大'][k]); L0.at(x + 0.6 + F / 2, 1.1, -0.1);
      hd.position.set(x - 0.42 - (rel ? Math.min(0.7, (T - 2.6) * 3) : 0), rel ? Math.min(0.25, (T - 2.6) * 1) : 0, -0.1); hd.visible = T < 3.4;
      rec = Math.max(rec, k); fl.forEach((f, i) => { const on = i < k || (i === k && u > 1); f.visible = on; f.position.set(X0 + DS[i] * SC, 0, -0.85); LF[i].show = on; }); L1.show = false;
    };
  },
});

// ---- 1枚目：風が「ほ」をおす ----
figure('fig3d-1', {
  bg: 0xdcebf5, size: 5, fov: 32, hemi: 1.6, sunI: 2.1, swing: 0.08, phMin: 0,
  cam: { tgt: [-0.2, 0.72, 0.1], dist: 8.1, th: -0.16, ph: 0.26 }, auto: 9,
  steps: [
    { b: '弱い風', note: '動く空気が「ほ」に当たると、空気が「ほ」をおします。弱い風では、おす力が小さく、車は2m10cmくらいで止まります。' },
    { b: '強い風', note: '強い風では、速い空気がどんどん当たるので、おす力が大きくなります。車は4m89cmくらいまで進みます。' },
  ],
  build(s) {
    floor(s); const S = s.scene, car = buggy(s, 0xd9583f, true), DS = [2.10, 4.89], FX = X0 - 0.95, fl = [0x3f8fc0, 0xd6352b].map(c => flag(s, c));
    // 送風機
    const fan = new THREE.Group(); fan.position.set(FX, 0, -0.1); S.add(fan); add(s, new THREE.CylinderGeometry(0.34, 0.38, 0.09, 36), 0x55707d, [0, 0.05, 0], fan); add(s, new THREE.CylinderGeometry(0.06, 0.07, 0.6, 18), 0x55707d, [-0.06, 0.35, 0], fan); for (const [r, x] of [[0.6, 0.12], [0.6, -0.12], [0.4, 0.14], [0.2, 0.15]]) { const q = add(s, new THREE.TorusGeometry(r, r > 0.5 ? 0.035 : 0.014, 10, 56), 0x7fa3b3, [x, 1.0, 0], fan); q.rotation.y = PI / 2; } const bl = new THREE.Group(); bl.position.set(0, 1.0, 0); fan.add(bl); for (let i = 0; i < 4; i++) { const h = new THREE.Group(); h.rotation.x = i * PI / 2; bl.add(h); const q = add(s, new THREE.SphereGeometry(0.25, 24, 14), 0x3f8fc0, [0, 0.3, 0], h); q.scale.set(0.12, 1.0, 0.62); q.rotation.y = 0.5; } const hb = add(s, new THREE.CylinderGeometry(0.1, 0.12, 0.3, 22), 0x37505c, [-0.02, 1.0, 0], fan); hb.rotation.z = PI / 2;
    // 空気の粒：送風機から出て、「ほ」に当たるとわきへ流れる
    const N = 150, am = new THREE.InstancedMesh(new THREE.CapsuleGeometry(0.02, 0.13, 4, 8).rotateZ(PI / 2), new THREE.MeshBasicMaterial({ color: 0x2f7fc0, transparent: true, opacity: 0.75 }), N), M = new THREE.Matrix4(), Q = new THREE.Quaternion(), p = new THREE.Vector3(), sc = new THREE.Vector3(), dir = new THREE.Vector3(), xa = new THREE.Vector3(1, 0, 0); am.frustumCulled = false; am.renderOrder = 4; S.add(am); const P = Array.from({ length: N }, () => { const a = rnd() * 2 * PI, r = Math.sqrt(rnd()) * 0.55; return { x: FX + rnd() * 0.7, y0: Math.cos(a) * r, z0: Math.sin(a) * r, o: 0, q: 0.8 + rnd() * 0.4 }; });
    const ar = arrow(RED, 0.065); S.add(ar); const L0 = s.label('', [0, 0, 0], { acc: true, pri: 3 }), L1 = s.label('風', [FX + 0.75, 1.75, 0]), L2 = s.label('ほ', [0, 0, 0]), LF = DS.map((d, i) => s.label(['弱い風：', '強い風：'][i] + txt(d), [X0 + d * SC, 0.95, -0.75], { pri: 1 }));
    return (t, dt) => {
      const k = s.step, T = s.st % 9, D = DS[k] * SC, dur = k ? 5.0 : 3.9, u = clamp((T - 1.4) / dur), e = u < 0.45 ? (u / 0.45) ** 2 * 0.42 : 0.42 + 0.58 * (1 - (1 - (u - 0.45) / 0.55) ** 2), x = X0 - 0.45 + D * e, on = sm(0.2, 0.9, T), V = [1.7, 3.6][k]; car.position.set(x, 0, -0.1); car.userData.w.forEach(w => { w.rotation.z = -x / 0.17; }); bl.rotation.x += dt * [5, 10][k];
      const far = clamp(1 - (x - X0) / (D + 0.6)), push = on * far * (1 - sm(0.55, 0.95, u)) * [0.55, 1.15][k], sl = car.userData.sail, a = sl.geometry.attributes.position, p0 = car.userData.p0, bu = 0.05 + 0.17 * push; for (let i = 0; i < a.count; i++) { const y = p0[i * 3 + 1] / 0.43, z = p0[i * 3 + 2] / 0.43; a.setX(i, bu * (1 - y * y) * (1 - z * z) + 0.008 * Math.sin(t * 9 + y * 4) * push); } a.needsUpdate = true; sl.geometry.computeVertexNormals();
      const SX = x - 0.02; P.forEach((o, i) => { const hit = o.x > SX - 0.42 && Math.abs(o.y0) < 0.6; let vx = V * o.q * clamp(1.15 - (o.x - FX) * 0.13, 0.35, 1); let y = 1.0 + o.y0, z = -0.1 + o.z0, sd = 0; const near = sm(SX - 0.55, SX - 0.06, o.x); if (o.x < SX + 0.02 && near > 0 && o.o === 0 && o.x > SX - 0.6) vx *= 1 - 0.72 * near; if (o.x >= SX - 0.12 && o.o === 0 && o.x < SX + 0.3) o.o = 0.001; if (o.o > 0) { o.o += dt * V * 0.9; vx = V * 0.18; } const sp = o.o + 0.1 * near, r = Math.hypot(o.y0, o.z0) + 0.05; y += o.y0 / r * sp; z += o.z0 / r * sp; o.x += vx * dt; if ((o.o === 0 && o.x > SX + 0.32) || o.o > 1.1 || (o.o > 0 && y < 0.05)) { o.x = FX + 0.15 - rnd() * 0.2; o.o = 0; const g = rnd() * 2 * PI, q = Math.sqrt(rnd()) * 0.55; o.y0 = Math.cos(g) * q; o.z0 = Math.sin(g) * q; } dir.set(vx, o.o > 0 ? o.y0 / r * V : 0, o.o > 0 ? o.z0 / r * V : 0).normalize(); Q.setFromUnitVectors(xa, dir); const w = on * (o.o > 0 ? 1 - o.o / 1.1 : 1) * sm(FX + 0.1, FX + 0.4, o.x); M.compose(p.set(o.x, y, z), Q, sc.set([0.8, 1.5][k] * w + 0.0001, w + 0.0001, w + 0.0001)); am.setMatrixAt(i, M); }); am.instanceMatrix.needsUpdate = true;
      const F = push * 0.95; ar.visible = F > 0.08; ar.set([x + 0.28, 1.02, -0.1], [x + 0.28 + F, 1.02, -0.1]); L0.show = F > 0.14 && u < 0.7; L0.set(k ? 'おす力：大' : 'おす力：小'); L0.at(x + 0.4 + F / 2, 1.2, -0.1); L2.show = T < 1.3; L2.at(x, 1.48, -0.1); L1.show = T < 3; fl.forEach((f, i) => { const v = i < k || (i === k && u >= 1); f.visible = v; f.position.set(X0 + DS[i] * SC, 0, -0.85); LF[i].show = v && !L0.show; });
    };
  },
});
