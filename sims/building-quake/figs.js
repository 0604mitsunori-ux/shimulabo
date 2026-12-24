// 地震とビル：解説の3D図解（①ゆれの周期が合ったビルだけが大きくゆれる ②制振と免震）
// 固有周期は本文と同じ T≒0.025×高さ、1階3.5m。ゆれ幅は「周期の合い具合」から計算（1自由度の強制振動）
import { THREE, figure, mat, add } from '../../assets/three/fig3d.js';
import { arrow } from '../../assets/three/anim3d.js';
import { tree, car } from '../../assets/three/kit3d.js';
const PI = Math.PI, cl = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
// 地面に対する屋上のゆれ（倍率と遅れ）。r＝固有周期÷ゆれの周期、z＝ゆれを吸いとる強さ
const resp = (r, z) => { const a = 1 - r * r, b = 2 * z * r, m = Math.hypot(a, b); return { k: r * r / m, ph: Math.atan2(b, a) }; };
const shape = u => Math.sin(PI / 2 * u);
// ゆれる地面（土の断面つき）
function soil(s, w, d) { const g = new THREE.Group(); s.scene.add(g); const top = add(s, new THREE.BoxGeometry(w, 0.16, d), 0xa9bd8c, [0, -0.08, 0], g), e = add(s, new THREE.BoxGeometry(w, 0.42, d), 0xa98a66, [0, -0.37, 0], g); top.castShadow = e.castShadow = false; const rd = add(s, new THREE.BoxGeometry(w, 0.02, d * 0.2), 0x8d949a, [0, 0.01, d * 0.36], g); rd.castShadow = false; for (let i = 0; i < 9; i++) add(s, new THREE.BoxGeometry(0.4, 0.022, 0.035), 0xffffff, [-w / 2 + 0.6 + i * (w - 1.2) / 8, 0.012, d * 0.36], g).castShadow = false; return g; }

const K = matchMedia('(max-width:640px)').matches ? 1 : 1.17;   // PCは横長なので、少し引いて上下の名札まで入れる
figure('fig3d-1', {
  bg: 0xdcebf4, size: 8, fov: 30, swing: 0.06, phMin: 0, cam: { tgt: [0, 2.05, 0], dist: 12.4 * K, th: 0.24, ph: 0.14 }, auto: 8,
  steps: [
    { b: '速いゆれ', note: '約0.4秒で1往復する、ガタガタと速いゆれ。5階建てのビルの固有周期と合うので、低いビルが大きくゆれます。' },
    { b: '中くらい', note: '約1.3秒で1往復するゆれ。こんどは、15階建てのビルが共振して、いちばん大きくゆれます。' },
    { b: 'ゆっくり', note: '約3秒で1往復する、ゆっくりしたゆれ（長周期地震動）。低いビルは地面といっしょに動くだけ。高いビルが大きくゆれます。' },
  ],
  build(s) {
    const G = soil(s, 10.4, 4), B = [[5, -3.3, 0xe7b65c, 1.5], [15, -0.5, 0x7fb0a4, 1.45], [35, 2.75, 0x8aa6c8, 1.55]].map(([n, x, col, w]) => ({ n, x, w, T: 0.025 * 3.5 * n, H: n * 0.13, col }));
    for (const [x, z, h] of [[-4.8, -1.2, 1], [-1.95, -1.3, 1.1], [0.95, 0.75, 0.75], [4.75, 0.5, 0.95], [4.6, -1.3, 1.15]]) { const t = tree({ h }); t.position.set(x, 0, z); G.add(t); } const c = car({ color: 0xd9483b }); c.scale.setScalar(0.25); c.position.set(-1.6, 0.02, 1.44); G.add(c);
    const fh = 0.13, tot = B.reduce((a, b) => a + b.n, 0), M = new THREE.Matrix4(), body = new THREE.InstancedMesh(new THREE.BoxGeometry(1, fh * 0.985, 1), mat(0xffffff), tot), win = new THREE.InstancedMesh(new THREE.BoxGeometry(1, fh * 0.52, 1), mat(0x4d7f9e, { roughness: 0.2, metalness: 0.1 }), tot); body.castShadow = body.receiveShadow = true; for (const m of [body, win]) { m.frustumCulled = false; s.scene.add(m); }
    let q = 0; const C = new THREE.Color(); B.forEach(b => { b.i0 = q; for (let i = 0; i < b.n; i++) body.setColorAt(q++, C.setHex(b.col)); });
    B.forEach(b => { b.roof = add(s, new THREE.BoxGeometry(b.w * 1.05, 0.07, 1.35), 0xf4f1ea); b.band = add(s, new THREE.BoxGeometry(1, 0.09, 0.09), new THREE.MeshBasicMaterial({ color: 0xd6352b, transparent: true, opacity: 0.9 })); b.band.castShadow = b.band.receiveShadow = false; b.ends = [0, 1].map(() => { const m = add(s, new THREE.ConeGeometry(0.13, 0.26, 16), new THREE.MeshBasicMaterial({ color: 0xd6352b })); m.castShadow = false; return m; }); b.old = add(s, new THREE.BoxGeometry(b.w, b.H, 1.24), new THREE.MeshBasicMaterial({ color: 0x33506a, transparent: true, opacity: 0.09, depthWrite: false }), [b.x, b.H / 2, 0]); b.old.castShadow = b.old.receiveShadow = false; b.lab = s.label('', [b.x, b.H, 0]); s.label(b.n + '階建て', [b.x, -0.34, 2.05]); });
    const TG = [0.44, 1.31, 3.06], AG = 0.055; let ph = 0; const R = B.map(b => ({ k: 0, ph: 0 })), hot = [0, 1, 2]; const ga = arrow(0x7a5a3c, 0.05), gb = arrow(0x7a5a3c, 0.05); s.scene.add(ga, gb); s.label('地面のゆれ', [-1.9, -0.98, 2.1]);
    return (t, dt) => {
      const Tg = TG[s.step], w = 2 * PI / Tg, on = cl(s.st / 2.2); ph += dt * w; const g = AG * (s.step === 0 ? 0.75 : 1) * on * Math.sin(ph); G.position.x = g; { const q = 0.42 + 0.2 * Math.sin(ph); ga.set([-1.9 + g * 2, -0.36, 2.12], [-2.34 - q * 0.5 + g * 2, -0.36, 2.12]); gb.set([-1.9 + g * 2, -0.36, 2.12], [-1.46 + q * 0.5 + g * 2, -0.36, 2.12]); }
      B.forEach((b, j) => { const r = resp(b.T / Tg, 0.06), A = AG * (s.step === 0 ? 0.75 : 1) * on, rel = r.k * A * Math.sin(ph - r.ph); for (let i = 0; i < b.n; i++) { const x = b.x + g + rel * shape((i + 1) / b.n), y = fh * (i + 0.5); M.makeScale(b.w, 1, 1.24); M.setPosition(x, y, 0); body.setMatrixAt(b.i0 + i, M); M.makeScale(b.w * 0.9, 1, 1.26); M.setPosition(x, y + 0.005, 0); win.setMatrixAt(b.i0 + i, M); }
        b.roof.position.set(b.x + g + rel, b.H + 0.03, 0); const am = Math.hypot(A + r.k * A * Math.cos(r.ph), r.k * A * Math.sin(r.ph)), hw = Math.max(0.02, am), y = b.H + 0.26, big = s.step === hot[j]; b.band.scale.x = hw * 2; b.band.position.set(b.x, y, 0); b.ends.forEach((m, e) => { const sg = e ? 1 : -1; m.rotation.z = -sg * PI / 2; m.position.set(b.x + sg * (hw + 0.08), y, 0); }); const col = big ? 0xd6352b : 0x7b8a96; b.band.material.color.setHex(col); b.ends.forEach(m => m.material.color.setHex(col)); b.lab.set(big ? '共振して大きくゆれる' : 'ゆれは小さい'); b.lab.el.classList.toggle('acc', big); b.lab.w = 0; b.lab.at(b.x, y + 0.14, 0); });
      body.instanceMatrix.needsUpdate = win.instanceMatrix.needsUpdate = true;
    };
  },
});

// ② 同じビル3つに、同じゆれ。そのまま／制振（吸いとる）／免震（周期をのばす）
figure('fig3d-2', {
  bg: 0xe6ece9, size: 8, fov: 30, swing: 0.06, phMin: 0, cam: { tgt: [0, 1.45, 0], dist: 12 * K, th: 0.26, ph: 0.16 }, auto: 8,
  steps: [
    { b: 'くらべる', note: '同じ高さのビルを、同じゆれでゆらしています。そのままのビルは、共振して大きくゆれます。', cam: { tgt: [0, 1.45, 0], dist: 12 * K, th: 0.26, ph: 0.16 } },
    { b: '制振を見る', note: '制振：建物の中のダンパーが、のびちぢみしてゆれを吸いとります。ゆれが大きく育ちません。', cam: { tgt: [0, 1.35, 0], dist: 7.6 * K, th: 0.16, ph: 0.12 } },
    { b: '免震を見る', note: '免震：ビルの下のやわらかいゴムの層だけが、大きくずれます。上のビルには、ゆれが伝わりにくくなります。', cam: { tgt: [3.25, 0.75, 0], dist: 6.4 * K, th: 0.3, ph: 0.12 } },
  ],
  build(s) {
    const G = soil(s, 10.6, 4), NF = 7, fh = 0.4, W = 1.75, D = 1.3, T0 = 1.6, A = 0.075, BX = [-3.3, 0, 3.3], names = ['そのまま', '制振', '免震'];
    const b = BX.map((x, j) => ({ x, r: resp([1, 1, 3.5 / T0][j], [0.055, 0.28, 0.12][j]), y0: j === 2 ? 0.3 : 0 }));
    const dum = new THREE.Object3D(), up = new THREE.Vector3(0, 1, 0), d = new THREE.Vector3(), inst = (geo, m, n) => { const o = new THREE.InstancedMesh(geo, m, n); o.castShadow = o.receiveShadow = true; o.frustumCulled = false; s.scene.add(o); return o; };
    const slab = inst(new THREE.BoxGeometry(W, 0.09, D), mat(0xf3efe6), 3 * (NF + 1)), core = inst(new THREE.BoxGeometry(W * 0.86, fh - 0.09, D * 0.8), mat(0x9cc3d6, { transparent: true, opacity: 0.42, roughness: 0.2, depthWrite: false }), 3 * NF), col = inst(new THREE.BoxGeometry(0.11, 1, 0.11), mat(0xc4b9a4), 3 * NF * 4); core.castShadow = false;
    const dA = inst(new THREE.CylinderGeometry(0.065, 0.065, 1, 14), mat(0xe8762d), NF - 1), dB = inst(new THREE.CylinderGeometry(0.03, 0.03, 1, 12), mat(0xdfe6ea, { metalness: 0.5, roughness: 0.3 }), NF - 1);
    const RL = 5, rub = inst(new THREE.CylinderGeometry(0.17, 0.17, 0.034, 24), mat(0x2b2f36), 4 * RL), stl = inst(new THREE.CylinderGeometry(0.18, 0.18, 0.014, 24), mat(0xb9c2c9, { metalness: 0.5, roughness: 0.35 }), 4 * (RL + 1));
    const pit = add(s, new THREE.BoxGeometry(W + 0.5, 0.05, D + 0.3), 0x7d858b, [3.3, 0.02, 0], G); pit.castShadow = false;
    const link = (o, i, p, q, L = 1) => { d.set(q[0] - p[0], q[1] - p[1], q[2] - p[2]); const len = d.length(); dum.position.set((p[0] + q[0]) / 2, (p[1] + q[1]) / 2, (p[2] + q[2]) / 2); dum.quaternion.setFromUnitVectors(up, d.normalize()); dum.scale.set(1, len * L, 1); dum.updateMatrix(); o.setMatrixAt(i, dum.matrix); };
    const put = (o, i, x, y, z) => { dum.position.set(x, y, z); dum.quaternion.identity(); dum.scale.set(1, 1, 1); dum.updateMatrix(); o.setMatrixAt(i, dum.matrix); };
    const L = b.map((q, j) => s.label(names[j], [q.x, 0, 0], { acc: true })), ld = s.label('ダンパー', [s.mobile ? 1.35 : 1.22, 1.2, D / 2 + 0.2]), lr = s.label('ゴムの層', [3.3, 0.02, D / 2 + 0.45]), lt = s.label('ビルは あまり動かない', [3.3, 1.75, D / 2]), lg = s.label('地面は動いている', [3.3, -0.42, 2.0]);
    const amps = b.map(q => { const m = add(s, new THREE.BoxGeometry(1, 0.08, 0.08), new THREE.MeshBasicMaterial({ color: 0xd6352b })); m.castShadow = m.receiveShadow = false; return m; }), ends = b.map(() => [0, 1].map(() => { const m = add(s, new THREE.ConeGeometry(0.12, 0.24, 16), new THREE.MeshBasicMaterial({ color: 0xd6352b })); m.castShadow = m.receiveShadow = false; return m; }));
    let ph = 0; return (t, dt) => {
      ph += dt * 2 * PI / T0; const on = cl(t / 2.2), a = A * on, g = a * Math.sin(ph); G.position.x = g; let c = 0, k = 0;
      b.forEach((q, j) => {
        const rel = q.r.k * a * Math.sin(ph - q.r.ph), X = i => q.x + g + (j === 2 ? rel : rel * shape(i / NF)), Y = i => q.y0 + i * fh + 0.05;      // 免震は建物がまるごと動く
        for (let i = 0; i <= NF; i++) put(slab, j * (NF + 1) + i, X(i), Y(i), 0);
        for (let i = 0; i < NF; i++) { put(core, k++, (X(i) + X(i + 1)) / 2, (Y(i) + Y(i + 1)) / 2, 0); for (const sx of [-1, 1]) for (const sz of [-1, 1]) link(col, c++, [X(i) + sx * (W / 2 - 0.09), Y(i), sz * (D / 2 - 0.08)], [X(i + 1) + sx * (W / 2 - 0.09), Y(i + 1), sz * (D / 2 - 0.08)]); }
        if (j === 1) for (let i = 0; i < NF - 1; i++) { const z = D / 2 + 0.06, sg = i % 2 ? -1 : 1, p = [X(i) - sg * 0.62, Y(i) + 0.06, z], e = [X(i + 1) + sg * 0.62, Y(i + 1) - 0.06, z], v = [e[0] - p[0], e[1] - p[1]], ln = Math.hypot(...v), f = 0.62 / ln; link(dB, i, p, e); link(dA, i, p, [p[0] + v[0] * f, p[1] + v[1] * f, z]); }
        if (j === 2) { let r = 0, w = 0; for (const sx of [-1, 1]) for (const sz of [-1, 1]) { for (let i = 0; i <= RL; i++) { const u = i / RL; put(stl, w++, q.x + sx * 0.62 + g + rel * u, 0.06 + u * 0.24, sz * 0.42); if (i < RL) put(rub, r++, q.x + sx * 0.62 + g + rel * (u + 0.5 / RL), 0.06 + (u + 0.5 / RL) * 0.24, sz * 0.42); } } }
        const am = Math.hypot(a + q.r.k * a * Math.cos(q.r.ph), q.r.k * a * Math.sin(q.r.ph)), y = q.y0 + NF * fh + 0.3; amps[j].scale.x = Math.max(0.03, am * 2); amps[j].position.set(q.x, y, 0); const cc = j ? 0x2f8f6d : 0xd6352b; amps[j].material.color.setHex(cc); ends[j].forEach((m, e) => { const sg = e ? 1 : -1; m.rotation.z = -sg * PI / 2; m.position.set(q.x + sg * (am + 0.08), y, 0); m.material.color.setHex(cc); }); L[j].at(q.x, y + 0.16, 0); L[j].show = s.step === 0 || s.step === j;
      });
      for (const o of [slab, core, col, dA, dB, rub, stl]) o.instanceMatrix.needsUpdate = true; ld.show = s.step === 1; lr.show = lg.show = lt.show = s.step === 2;
    };
  },
});
