// キツネとウサギ：解説の3D図解（①4つの場面のくり返し ②らせん＝正面は輪・横は波）。数の動きは、このページのシミュと同じ式・はじめの設定で計算（α1.1 β0.4 δ0.1 γ0.4、R=10 F=4 から）
import { THREE, figure, mat, add } from '../../assets/three/fig3d.js';
import { arrow } from '../../assets/three/anim3d.js';
import { tree } from '../../assets/three/kit3d.js';
const cl = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x)), mix = (a, b, k) => a + (b - a) * k, sm = x => { x = cl(x); return x * x * (3 - 2 * x); };
let seed = 23; const rnd = () => (seed = seed * 16807 % 2147483647) / 2147483647;
const DT = 0.01, S = []; { let R = 10, F = 4; const f = (r, q) => [1.1 * r - 0.4 * r * q, 0.04 * r * q - 0.4 * q]; for (let i = 0; i < 4200; i++) { S.push([R, F]); const a = f(R, F), b = f(R + DT / 2 * a[0], F + DT / 2 * a[1]), c = f(R + DT / 2 * b[0], F + DT / 2 * b[1]), d = f(R + DT * c[0], F + DT * c[1]); R += DT / 6 * (a[0] + 2 * b[0] + 2 * c[0] + d[0]); F += DT / 6 * (a[1] + 2 * b[1] + 2 * c[1] + d[1]); } }
const at = t => { const q = cl(t / DT, 0, S.length - 2), i = Math.floor(q), k = q - i; return [mix(S[i][0], S[i + 1][0], k), mix(S[i][1], S[i + 1][1], k)]; };
const QT = [2.54, 5.53, 7.8, 9.72, 12.25], T0 = QT[0], PER = QT[4] - QT[0];       // つり合いの数（ウサギ10・キツネ2.75）をまたぐ時刻
const RC = 0x3fae6a, FC = 0xf08a34;

figure('fig3d-1', {
  bg: 0xcfe6ee, size: 7, fov: 30, hemi: 1.6, swing: 0.06, phMin: 0.08, cam: { tgt: [0, 0.92, 0], dist: 11.6, th: 0, ph: 0.4 }, auto: 7,
  steps: [
    { b: 'ウサギ増', note: 'キツネが少ないので、食べられるウサギが少ない。ウサギはどんどんふえます。' },
    { b: 'キツネ増', note: 'えさのウサギがたっぷりいるので、少しおくれてキツネもふえはじめます。' },
    { b: 'ウサギ減', note: 'キツネが多くなりすぎると、ウサギは生まれるより食べられる方が多くなり、へっていきます。' },
    { b: 'キツネ減', note: 'えさのウサギが足りなくなり、おくれてキツネもへります。すると食べられるウサギがへり、はじめにもどります。' },
  ],
  build(s) {
    add(s, new THREE.CylinderGeometry(4.4, 4.25, 0.35, 90), [mat(0x9c7a55), mat(0x9cc27c), mat(0x9c7a55)], [0, -0.175, 0]).castShadow = false;
    const inst = (geo, m, n) => { const o = new THREE.InstancedMesh(geo, m, n); o.castShadow = o.receiveShadow = true; o.frustumCulled = false; s.scene.add(o); return o; }, M = new THREE.Matrix4(), W = new THREE.Matrix4(), Q = new THREE.Quaternion(), Y = new THREE.Vector3(0, 1, 0), P = new THREE.Vector3(), V = new THREE.Vector3();
    // 部品をまとめて描く動物（前＝+x）
    const part = (geo, sx, sy, sz, x, y, z, rz = 0) => { const g = geo.clone(); g.scale(sx, sy, sz); if (rz) g.rotateZ(rz); g.translate(x, y, z); return g; }, sp = new THREE.SphereGeometry(1, 10, 7), cone = new THREE.ConeGeometry(1, 1, 7);
    const mR = mat(0xf7f3ea, { roughness: 0.95 }), mP = mat(0xe9a7a0), mF = mat(0xe87c2a, { roughness: 0.85 }), mW = mat(0xfffaf0), mK = mat(0x2b2622);
    const rab = [[part(sp, 0.13, 0.1, 0.09, 0, 0.1, 0), mR], [part(sp, 0.07, 0.068, 0.062, 0.13, 0.19, 0), mR], [part(sp, 0.02, 0.085, 0.026, 0.1, 0.31, 0.032, 0.18), mR], [part(sp, 0.02, 0.085, 0.026, 0.1, 0.31, -0.032, 0.18), mR], [part(sp, 0.04, 0.04, 0.04, -0.13, 0.12, 0), mW]];
    const fox = [[part(sp, 0.27, 0.13, 0.12, 0, 0.27, 0), mF], [part(sp, 0.12, 0.11, 0.12, 0.31, 0.4, 0), mF], [part(cone, 0.06, 0.16, 0.06, 0.45, 0.37, 0, -Math.PI / 2), mW], [part(cone, 0.045, 0.12, 0.045, 0.29, 0.54, 0.07), mF], [part(cone, 0.045, 0.12, 0.045, 0.29, 0.54, -0.07), mF], [part(sp, 0.19, 0.075, 0.075, -0.4, 0.33, 0, -0.5), mF], [part(sp, 0.07, 0.055, 0.055, -0.56, 0.42, 0, -0.5), mW], [part(sp, 0.025, 0.025, 0.025, 0.54, 0.37, 0), mK], ...[[0.16, 0.06], [0.16, -0.06], [-0.17, 0.06], [-0.17, -0.06]].map(([x, z]) => [part(sp, 0.032, 0.13, 0.032, x, 0.12, z), mK])];
    const NR = 94, NF = 22, iR = rab.map(q => inst(q[0], q[1], NR)), iF = fox.map(q => inst(q[0], q[1], NF));
    const spot = (n, d, lim, bad) => { const o = []; let g = 0; while (o.length < n && g++ < 20000) { const r = Math.sqrt(rnd()) * lim, a = rnd() * 6.283, x = r * Math.cos(a), z = r * Math.sin(a) * 0.86 + 0.35; if (z < -2.3 || o.concat(bad).some(p => Math.hypot(p[0] - x, p[1] - z) < d)) continue; o.push([x, z, rnd() * 6.283, rnd() * 9, 0]); } return o; }, pF = spot(NF, 0.75, 3.6, []), pR = spot(NR, 0.31, 3.9, pF.map(p => p));
    for (const [x, z, h] of [[-3.7, -1.5, 1.2], [3.75, -1.4, 1.35], [-3.2, -2.35, 1.5], [3.1, -2.4, 1.1]]) { const t = tree({ h }); t.position.set(x, 0, z); s.scene.add(t); }
    // うしろの板：1回りぶんの波
    const BW = 5.7, BH = 1.95, by = 0.8, bz = -2.75, bd = new THREE.Group(); s.scene.add(bd); add(s, new THREE.BoxGeometry(BW + 0.5, BH + 0.4, 0.08), 0xfdfcf6, [0, by + BH / 2, bz - 0.08], bd); for (const x of [-1.9, 1.9]) add(s, new THREE.CylinderGeometry(0.06, 0.06, 1, 10), 0x8a6242, [x, 0.3, bz - 0.12], bd);
    const px = u => mix(-BW / 2, BW / 2, u), yR = r => by + r / 18.6 * BH, yF = f => by + f / 18.6 * BH * 2.6, crv = (y, k, c) => { const c3 = new THREE.CatmullRomCurve3(Array.from({ length: 60 }, (_, i) => { const u = i / 59, v = at(T0 + u * PER); return new THREE.Vector3(px(u), y(v[k]), bz + 0.02); })), m = add(s, new THREE.TubeGeometry(c3, 150, 0.035, 8), new THREE.MeshBasicMaterial({ color: c })); m.castShadow = false; return m; }; crv(yR, 0, RC); crv(yF, 1, FC);
    const band = add(s, new THREE.PlaneGeometry(1, BH + 0.3), new THREE.MeshBasicMaterial({ color: 0xffe9a0 }), [0, by + BH / 2, bz - 0.03]); band.castShadow = false; const dR = add(s, new THREE.SphereGeometry(0.1, 16, 12), new THREE.MeshBasicMaterial({ color: 0x1f8a4c })), dF = add(s, new THREE.SphereGeometry(0.1, 16, 12), new THREE.MeshBasicMaterial({ color: 0xd2600f })); dR.castShadow = dF.castShadow = false;
    const lR = s.label('ウサギの数', [-1.9, by + BH + 0.32, bz], { pri: 1 }), lF = s.label('キツネの数', [1.9, by + BH + 0.32, bz]); for (const [l, c] of [[lR, '#1f7d47'], [lF, '#c4560c']]) { l.el.style.background = l.el.style.borderColor = c; l.el.style.color = '#fff'; }
    return (t, dt) => {
      const k = s.step, q = sm(cl((s.st - 0.4) / 4.6)), T = mix(QT[k], QT[k + 1], q), [R, F] = at(T), nR = R * 5, nF = F * 5, u = (T - T0) / PER;
      pR.forEach((p, i) => { p[4] += (cl(nR - i) - p[4]) * Math.min(1, dt * 5 + (dt ? 0 : 1)); const hop = Math.abs(Math.sin(t * 3.2 + p[3])), w = Math.max(1e-4, p[4]) * 1.12, a = p[2] + 0.5 * Math.sin(t * 0.4 + p[3]); Q.setFromAxisAngle(Y, a); W.compose(P.set(p[0] + 0.05 * Math.cos(t + p[3]), hop * hop * 0.09, p[1]), Q, V.set(w, w, w)); for (const m of iR) m.setMatrixAt(i, W); }); for (const m of iR) m.instanceMatrix.needsUpdate = true;
      pF.forEach((p, i) => { p[4] += (cl(nF - i) - p[4]) * Math.min(1, dt * 5 + (dt ? 0 : 1)); const a = p[2] + t * 0.55, w = Math.max(1e-4, p[4]) * 1.05; Q.setFromAxisAngle(Y, -a - Math.PI / 2); W.compose(P.set(p[0] + 0.2 * Math.cos(a), 0.02 * Math.abs(Math.sin(t * 6 + p[3])), p[1] + 0.2 * Math.sin(a)), Q, V.set(w, w, w)); for (const m of iF) m.setMatrixAt(i, W); }); for (const m of iF) m.instanceMatrix.needsUpdate = true;
      const a = (QT[k] - T0) / PER, b = (QT[k + 1] - T0) / PER; band.scale.x = (b - a) * BW; band.position.x = px((a + b) / 2); dR.position.set(px(u), yR(R), bz + 0.06); dF.position.set(px(u), yF(F), bz + 0.06);
      lR.set(k === 0 ? 'ウサギ ふえる' : k === 1 ? 'ウサギ まだふえる' : k === 2 ? 'ウサギ へる' : 'ウサギ まだへる'); lF.set(k === 0 ? 'キツネ まだへる' : k === 1 ? 'キツネ ふえる' : k === 2 ? 'キツネ まだふえる' : 'キツネ へる');
    };
  },
});

// ② 同じ動きを、正面から見ると輪、横から見ると波
figure('fig3d-2', {
  bg: 0x14203a, size: 6, fov: 11, hemi: 1.8, swing: 0, phMin: 0, shadows: false, cam: { tgt: [0, 0, 0], dist: 31, th: -0.62, ph: 0.3 }, auto: 7,
  steps: [
    { b: 'ななめ', note: '時間が進むと、ウサギの数とキツネの数の組み合わせは、らせんをえがいて進みます。', cam: { tgt: [0, 0, 0], dist: 32, th: -0.72, ph: 0.34 } },
    { b: '正面から', note: '正面から見ると、時間がかさなって1つの輪になります。シミュの右の小さな図はこれです。同じ所をぐるぐる回るので、終わりがありません。', cam: { tgt: [0, 0, 0], dist: 26, th: 0, ph: 0 } },
    { b: '横から', note: '横から見ると、キツネの数がふえたりへったりする波になります。シミュの左のグラフのオレンジの線と同じ形です。', cam: { tgt: [0, 0, 0], dist: 30, th: -Math.PI / 2, ph: 0 } },
    { b: '上から', note: '上から見ると、ウサギの数の波になります。輪も波も、同じ1本の線を別の向きから見たものです。', cam: { tgt: [0, 0, 0], dist: 30, th: -Math.PI / 2, ph: 1.5 } },
  ],
  build(s) {
    const ZL = 6.2, TT = PER * 3, X = r => (r - 11.4) * 0.205, Y = f => (f - 2.9) * 1.15, Z = u => mix(-ZL / 2, ZL / 2, u), v3 = (u, o = new THREE.Vector3()) => { const [r, f] = at(T0 + u * TT); return o.set(X(r), Y(f), Z(u)); };
    const c = new THREE.CatmullRomCurve3(Array.from({ length: 200 }, (_, i) => v3(i / 199))), g = new THREE.TubeGeometry(c, 420, 0.055, 10), col = new Float32Array(g.attributes.position.count * 3), a = new THREE.Color(0x7d6bff), b = new THREE.Color(0x4fd0ff), q = new THREE.Color(); for (let i = 0; i < g.attributes.position.count; i++) { q.copy(a).lerp(b, (g.attributes.position.getZ(i) + ZL / 2) / ZL); col.set([q.r, q.g, q.b], i * 3); } g.setAttribute('color', new THREE.BufferAttribute(col, 3)); s.scene.add(new THREE.Mesh(g, mat(0xffffff, { vertexColors: true, roughness: 0.4, emissive: 0x33406a, emissiveIntensity: 0.5 })));
    // 箱のわく（うすい線）
    const xa = -1.75, xb = 1.75, ya = -1.62, yb = 1.55, box = new THREE.LineSegments(new THREE.EdgesGeometry(new THREE.BoxGeometry(xb - xa, yb - ya, ZL + 0.3)), new THREE.LineBasicMaterial({ color: 0x5d7199 })); box.position.set((xa + xb) / 2, (ya + yb) / 2, 0); s.scene.add(box);
    const aR = arrow(0x57d98a, 0.045), aF = arrow(0xff9d4a, 0.045), aT = arrow(0xdfe7f5, 0.045); s.scene.add(aR, aF, aT); const dot = new THREE.Mesh(new THREE.SphereGeometry(0.17, 24, 16), new THREE.MeshBasicMaterial({ color: 0xffffff })); s.scene.add(dot);
    const lR = s.label('ウサギの数', [0, 0, 0]), lF = s.label('キツネの数', [0, 0, 0]), lT = s.label('時間', [0, 0, 0]), lN = s.label('いま', [0, 0, 0], { acc: true });
    return t => {
      const k = s.step, u = (t * 0.06) % 1; v3(u, dot.position); lN.at(dot.position.x, dot.position.y + 0.2, dot.position.z); lN.show = k === 0;
      const zf = ZL / 2 + 0.15, zb = -zf; aR.visible = k !== 2; aF.visible = k !== 3; aT.visible = k !== 1;
      if (k === 3) { aR.set([xa, yb, zb], [xb, yb, zb]); aT.set([xa, yb, zb], [xa, yb, zf]); lR.at(xb - 0.1, yb, zb + 0.55); lT.at(xa - 0.35, yb, zf - 0.4); }
      else if (k === 2) { aF.set([xa, ya, zb], [xa, yb, zb]); aT.set([xa, ya, zb], [xa, ya, zf]); lF.at(xa, yb - 0.1, zb + 0.55); lT.at(xa, ya - 0.42, zf - 0.4); }
      else { aR.set([xa, ya, zf], [xb, ya, zf]); aF.set([xa, ya, zf], [xa, yb, zf]); aT.set([xa, ya, zb], [xa, ya, zf]); if (k === 1) { lR.at(0.3, ya - 0.34, zf); lF.at(xa + 0.05, yb + 0.04, zf); } else { lR.at(0.6, ya - 0.45, zf); lF.at(xa, yb + 0.1, zf); lT.at(xa, ya - 0.45, -0.6); } }
      lR.show = k !== 2; lF.show = k !== 3; lT.show = k !== 1;
    };
  },
});
