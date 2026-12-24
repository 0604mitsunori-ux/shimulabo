// 色覚テスト：解説の3D図解。1枚目＝目の断面と、網膜にならぶ3種類の錐体／2枚目＝どの錐体の働きがちがうと、どの向きの色が区別しにくいか
// 2枚目の玉の色は Machado ほか(2009) の色覚シミュレーションの行列で計算（光の強さに直してから掛ける）
import { THREE, figure, mat, add, flow } from '../../assets/three/fig3d.js';
const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), PI = Math.PI, lerp = (a, b, k) => a + (b - a) * k;
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), sm = (a, b, x) => { x = clamp((x - a) / (b - a)); return x * x * (3 - 2 * x); };
const rnd = (seed => () => (seed = (seed * 16807) % 2147483647) / 2147483647)(7321);
const CL = 0xe5594a, CM = 0x45b06a, CS = 0x4a7be8;                          // L・M・S錐体の色分け（見分けるための色）
// 錐体1個：左（光が来る側）が丸い体、右（目の外側）が細くとがった先。長さ L
const coneGeo = L => { const p = [[0.02, 0], [0.13, 0.03], [0.2, 0.12], [0.22, 0.26], [0.2, 0.42], [0.185, 0.52], [0.16, 0.56], [0.15, 0.6], [0.12, 0.74], [0.085, 0.88], [0.05, 0.98], [0.005, 1]].map(q => new THREE.Vector2(q[0], q[1] * L)); const g = new THREE.LatheGeometry(p, 18); g.rotateZ(-PI / 2); return g; };

// 上の列から、なるべく離れた L・M・S を1個ずつ選ぶ
const pickTop = a => { let best = null, bd = -1; const of = k => a.filter(q => q[0] === k); for (const l of of(0)) for (const m of of(1)) for (const c of of(2)) { const d = Math.min(Math.abs(l[1] - m[1]), Math.abs(m[1] - c[1]), Math.abs(l[1] - c[1])); if (d > bd) { bd = d; best = [l, m, c]; } } return best.map(q => [q[1], q[2]]); };

// ---- 1枚目：目の断面 → 網膜の細胞 ----
figure('fig3d-1', {
  bg: 0x142434, size: 6, fov: 30, hemi: 1.7, sunI: 2.3, swing: 0.1, phMin: -0.2,
  cam: { tgt: [0.1, 0, 0], dist: 10.4, th: 0.16, ph: 0.2 }, auto: 7,
  steps: [
    { b: '目の断面', note: '目に入った光は、レンズ（水晶体）を通って、いちばん奥の網膜にとどきます。', cam: { tgt: [-0.2, 0, 0], dist: 10.4, th: 0.16, ph: 0.2 } },
    { b: '並ぶ細胞', note: '網膜を大きくした所。色を感じる細胞（錐体）が3種類まざって並んでいます。', cam: { tgt: [-0.1, -0.05, 0], dist: 10, th: -0.72, ph: 0.4 }, sec: 8 },
    { b: '赤い光', note: '赤い光が来ると、L錐体が強く反応し、M錐体は弱く、S錐体はほとんど反応しません。', cam: { tgt: [-0.1, -0.05, 0], dist: 10, th: -0.72, ph: 0.4 } },
    { b: '青い光', note: '青い光では、S錐体が強く反応します。3種類の反応の強さの組み合わせから、脳が色を見分けます。', cam: { tgt: [-0.1, -0.05, 0], dist: 10, th: -0.72, ph: 0.4 } },
  ],
  build(s) {
    const eye = new THREE.Group(), pat = new THREE.Group(); s.scene.add(eye, pat); const R = 2;
    // 半分に切った球（切り口は手前）。上を左（光の来る側）へ向ける
    const half = (r, a, m) => { const g = new THREE.SphereGeometry(r, 48, 48, PI, PI, a, PI - a); g.rotateZ(PI / 2); const o = new THREE.Mesh(g, m); o.receiveShadow = true; eye.add(o); return o; };
    const rim = (r0, r1, a, m, z = 0) => { const o = new THREE.Mesh(new THREE.RingGeometry(r0, r1, 80, 1, PI + a, PI * 2 - 2 * a), m); o.position.z = z; eye.add(o); return o; };
    const white = mat(0xf4f1ea, { side: THREE.DoubleSide }), ret = mat(0xe8895e, { side: THREE.DoubleSide, roughness: 0.6 }), cho = mat(0x8e3f35, { side: THREE.DoubleSide });
    half(R, 0.62, white); half(1.86, 0.74, cho); half(1.8, 0.86, ret);
    rim(1.9, R, 0.62, white); rim(1.84, 1.9, 0.72, cho, 0.002); rim(1.76, 1.84, 0.86, ret, 0.004);
    const cg = new THREE.SphereGeometry(1.32, 36, 24, PI, PI, 0, 1.06); cg.rotateZ(PI / 2); const cor = new THREE.Mesh(cg, mat(0xbfe6f5, { transparent: true, opacity: 0.42, side: THREE.DoubleSide, roughness: 0.1, depthWrite: false })); cor.position.x = -0.98; eye.add(cor);
    const corR = new THREE.Mesh(new THREE.RingGeometry(1.25, 1.32, 40, 1, PI - 1.06, 2.12), mat(0xcdeefa, { side: THREE.DoubleSide })); corR.position.set(-0.98, 0, 0.003); eye.add(corR);
    const iris = new THREE.Mesh(new THREE.CylinderGeometry(1.13, 1.13, 0.1, 40, 1, false), mat(0x6b4a2c)); // 虹彩（黒目のまわり）は切り口の2枚の板と奥の輪で表す
    iris.geometry.dispose(); iris.geometry = new THREE.RingGeometry(0.42, 1.14, 40, 1, PI / 2 * 0, PI); iris.material.side = THREE.DoubleSide; iris.rotation.set(-PI / 2, PI / 2, 0, 'YXZ'); iris.rotation.set(0, 0, 0); iris.geometry.rotateX(-PI / 2); iris.geometry.rotateZ(PI / 2); iris.position.x = -1.52; eye.add(iris);
    for (const q of [-1, 1]) { const b = add(s, new THREE.BoxGeometry(0.1, 0.72, 0.05), 0x6b4a2c, [-1.52, q * 0.78, 0], eye); b.castShadow = false; }
    const lens = new THREE.Mesh(new THREE.SphereGeometry(1, 36, 26), mat(0xd9f2ff, { transparent: true, opacity: 0.55, roughness: 0.05, depthWrite: false })); lens.scale.set(0.34, 0.78, 0.78); lens.position.x = -1.18; eye.add(lens);
    const ner = add(s, new THREE.CylinderGeometry(0.3, 0.26, 1.3, 26), 0xf0d59c, [2.42, -0.72, -0.25], eye); ner.rotation.z = -PI / 2 - 0.28;
    // 光の束：平行に入り、網膜の1点に集まる
    const beam = new THREE.Mesh(new THREE.ConeGeometry(0.4, 2.95, 30, 1, true), new THREE.MeshBasicMaterial({ color: 0xfff0b0, transparent: true, opacity: 0.2, side: THREE.DoubleSide, depthWrite: false })); beam.rotation.z = -PI / 2; beam.position.x = 0.32; eye.add(beam);
    const beam2 = new THREE.Mesh(new THREE.CylinderGeometry(0.4, 0.4, 3.3, 30, 1, true), beam.material); beam2.rotation.z = PI / 2; beam2.position.x = -2.8; eye.add(beam2);
    const N = 70, ray = new THREE.InstancedMesh(new THREE.SphereGeometry(0.045, 10, 8), new THREE.MeshBasicMaterial({ color: 0xffe28a }), N); ray.frustumCulled = false; eye.add(ray); const M4 = new THREE.Matrix4(), rays = Array.from({ length: N }, (_, i) => [i / N, Math.sqrt(rnd()) * 0.36, rnd() * 6.283]);
    const mark = new THREE.Mesh(new THREE.TorusGeometry(0.2, 0.035, 10, 30), new THREE.MeshBasicMaterial({ color: 0xfff27a })); mark.rotation.y = PI / 2; mark.position.set(1.74, 0, 0); eye.add(mark);
    // 網膜の一部：錐体（色）と、すき間の細い桿体（灰色）。光は左から、とがった先は右（目の外側）
    const back = add(s, new THREE.BoxGeometry(0.22, 3.5, 4.3), 0x6d3a33, [1.42, 0, 0], pat); back.castShadow = false;
    const kinds = [[], [], []], topRow = [], rods = [], D = 0.58; let n = 0;
    for (let j = -3; j <= 3; j++) for (let i = -3; i <= 3; i++) { const z = i * D + (j % 2 ? D / 2 : 0) - D / 4, y = j * D * 0.84; const k = (i * 2 + j * 3 + 21) % 9 === 0 ? 2 : (rnd() < 0.56 ? 0 : 1); kinds[k].push([z, y]); if (j === 3) topRow.push([k, z, y]); rods.push([z + D / 2, y + 0.05]); n++; }
    const cg2 = coneGeo(2.35), mats = [CL, CM, CS].map(c => mat(c, { roughness: 0.4, emissive: c, emissiveIntensity: 0 })), ims = kinds.map((a, k) => { const m = new THREE.InstancedMesh(cg2, mats[k], a.length); a.forEach((p, i) => { M4.makeTranslation(-1.1, p[1], p[0]); m.setMatrixAt(i, M4); }); m.castShadow = m.receiveShadow = true; m.frustumCulled = false; pat.add(m); return m; });
    const rg = new THREE.CylinderGeometry(0.055, 0.055, 2.2, 8); rg.rotateZ(PI / 2); const rm = new THREE.InstancedMesh(rg, mat(0xaebbc4), rods.length); rods.forEach((p, i) => { M4.makeTranslation(0.18, p[1], p[0]); rm.setMatrixAt(i, M4); }); rm.frustumCulled = false; pat.add(rm);
    const PN = 90, pm = new THREE.MeshBasicMaterial({ color: 0xffffff }), pg = new THREE.InstancedMesh(new THREE.SphereGeometry(0.055, 10, 8), pm, PN); pg.frustumCulled = false; pat.add(pg); const ph = Array.from({ length: PN }, () => [rnd(), (rnd() - 0.5) * 3.4, (rnd() - 0.5) * 3.7, 0.8 + rnd() * 0.4]);
    const A0 = s.label('光', [-3.4, 0.5, 0]), A1 = s.label('水晶体', [-1.18, 0.85, 0]), A2 = s.label('網膜', [1.35, 1.35, 0], { acc: true }), A3 = s.label('視神経', [2.6, -1.0, 0]), A4 = s.label('ここを拡大', [1.5, -0.42, 0.1]);
    const B0 = s.label('光が来る側', [-2.2, -1.75, 1.6]), PK = pickTop(topRow), [B1, B2, B3] = PK.map((q, i) => s.label('LMS'[i] + '錐体', [[-0.45, -1.15, -0.45][i], q[1] + 0.24, q[0]]));
    const RES = [[0, 0, 0], [0, 0, 0], [1, 0.22, 0.02], [0.1, 0.2, 1]], cur = [0, 0, 0], colP = [0, 0xffffff, 0xff5a48, 0x5a8cff].map(c => new THREE.Color(c)); let mix = 0; pat.visible = false;
    s.onStep = i => { if (i === 1 && !pat.visible) { s.cam.tgt.set(1.3, 0, 0); s.cam.dist = 3.4; mix = 0; } };
    return (t, dt) => {
      const k = s.step, e = Math.min(1, dt * 5); eye.visible = k === 0; pat.visible = k > 0; if (k > 0) mix = Math.min(1, mix + dt * 1.6); pat.scale.setScalar(lerp(0.35, 1, sm(0, 1, mix)));
      if (k === 0) { mix = 0; rays.forEach((r, i) => { const u = (r[0] + t * 0.22) % 1, x = lerp(-4.4, 1.76, u), rr = x < -1.15 ? r[1] : r[1] * clamp((1.78 - x) / 2.93); M4.makeTranslation(x, rr * Math.cos(r[2]), rr * Math.sin(r[2])); ray.setMatrixAt(i, M4); }); ray.instanceMatrix.needsUpdate = true; mark.scale.setScalar(1 + 0.15 * Math.sin(t * 4)); }
      else { pm.color.copy(colP[k]); ph.forEach((p, i) => { const u = (p[0] + t * 0.3 * p[3]) % 1, x = lerp(-3.6, -0.9, u), z = Math.min(1, Math.min(u * 8, (1 - u) * 8)); M4.makeScale(z * 3.2, z * 0.7, z * 0.7); M4.setPosition(x, p[1], p[2]); pg.setMatrixAt(i, M4); }); pg.instanceMatrix.needsUpdate = true; }
      mats.forEach((m, i) => { cur[i] += (RES[k][i] - cur[i]) * e; m.emissiveIntensity = cur[i] * (0.55 + 0.2 * Math.sin(t * 5)); m.color.setHex([CL, CM, CS][i]); if (k > 1) m.color.multiplyScalar(lerp(1, lerp(0.13, 1.1, cur[i]), sm(0.2, 1, s.st))); });
      for (const l of [A0, A1, A2, A3, A4]) l.show = k === 0; for (const l of [B0, B1, B2, B3]) l.show = k > 0 && mix > 0.7;
      B1.set(k === 2 ? 'L：強い' : k === 3 ? 'L：弱い' : 'L錐体'); B2.set(k > 1 ? 'M：弱い' : 'M錐体'); B3.set(k === 2 ? 'S：ほぼ0' : k === 3 ? 'S：強い' : 'S錐体');
    };
  },
});

// ---- 2枚目：どの錐体がちがうと、どの向きの色がむずかしいか ----
const MX = [null,
  [[0.152286, 1.052583, -0.204868], [0.114503, 0.786281, 0.099216], [-0.003882, -0.048116, 1.051998]],
  [[0.367322, 0.860646, -0.227968], [0.280085, 0.672501, 0.047413], [-0.01182, 0.04294, 0.968881]],
  [[1.255528, -0.076749, -0.178779], [-0.078411, 0.930809, 0.147602], [0.004733, 0.691367, 0.3039]]];
const ROW = [[0xfc635d, 0xde8455, 0xbc9d4c, 0x8aab52, 0x3db053], [0x858eeb, 0x9f97c4, 0xafa09c, 0xb9a973, 0xbdb344]];
figure('fig3d-2', {
  bg: 0xf1efe9, size: 5, fov: 30, hemi: 1.75, sunI: 1.9, swing: 0.08, phMin: 0,
  cam: { tgt: [0, 0.42, 0.75], dist: 10.8, th: 0, ph: 0.52 }, auto: 7,
  steps: [
    { b: 'そろう', note: '3種類の錐体がそろっていると、「赤〜緑」と「青〜黄」の両方の向きを細かく区別できます。' },
    { b: 'L錐体', note: 'L錐体の働きがちがう場合（1型色覚）。赤〜緑の向きが似た色になり、赤が暗めに感じられます。' },
    { b: 'M錐体', note: 'M錐体の働きがちがう場合（2型色覚）。こちらも、赤〜緑の向きが似た色になります。' },
    { b: 'S錐体', note: 'S錐体の働きがちがう場合（3型色覚・まれ）。青〜黄の向きの差が小さくなります。' },
  ],
  build(s) {
    const mb = s.mobile, LY = mb ? -0.1 : 0, Z1 = mb ? 1.35 : 1.22, Z2 = mb ? 3.35 : 3.28; if (mb) { s.setCam({ tgt: [0, 0.6, 0.5], dist: 9.6 }); s.cam.tgt.copy(s.goal.tgt); s.cam.dist = 9.6; }   // スマホは名札が大きく見えるので、寄って少し下にずらす
    const top = add(s, new THREE.CylinderGeometry(4.6, 4.7, 0.3, 80), 0xe2ddd2, [0, -0.15, 0.7]); top.castShadow = false;
    const g = coneGeo(1.75); g.rotateZ(PI / 2); g.translate(0, 0.02, 0);          // 丸い体を下、とがった先を上に立てる（大きさは強調）
    const cols = [CL, CM, CS], cones = cols.map((c, i) => { const q = new THREE.Group(); q.position.set((i - 1) * 2, 0, -1.35); s.scene.add(q); const m = mat(c, { roughness: 0.35, emissive: c, emissiveIntensity: 0.12, transparent: true }); const o = new THREE.Mesh(g, m); o.scale.set(2, 1, 2); o.castShadow = true; q.add(o); return { q, m, o }; });
    const bg = new THREE.SphereGeometry(0.4, 34, 24), src = ROW.map(r => r.map(c => new THREE.Color(c))), tmpC = new THREE.Color();
    const balls = ROW.map((r, j) => { const tr = add(s, new THREE.BoxGeometry(5.3, 0.14, 1.0), 0xffffff, [0, 0.07, j ? 2.55 : 0.55]); tr.castShadow = false; return r.map((c, i) => { const m = new THREE.MeshStandardMaterial({ color: c, roughness: 0.55, emissive: c, emissiveIntensity: 0.16 }); m.toneMapped = false; return add(s, bg, m, [(i - 2) * 1.02, 0.52, j ? 2.55 : 0.55]); }); });
    // どの錐体がどの列に関係するか（働きがちがう錐体から、むずかしくなる列へ）
    const ring = [0, 1].map(j => { const o = new THREE.Mesh(new THREE.TorusGeometry(1, 0.03, 8, 90), new THREE.MeshBasicMaterial({ color: 0xe06a2c })); o.scale.set(2.86, 0.72, 1); o.rotation.x = PI / 2; o.position.set(0, 0.17, j ? 2.55 : 0.55); s.scene.add(o); return o; });
    const L = ['L錐体', 'M錐体', 'S錐体'].map((n, i) => s.label(n, [(i - 1) * 2, 1.9, -1.35])), R0 = s.label('赤〜緑の向き', [-1.3, LY, Z1]), R1 = s.label('青〜黄の向き', [-1.3, LY, Z2]), W = s.label('区別しにくい', [1.3, LY, Z1], { acc: true });
    const w = [1, 0, 0, 0], dim = [0, 0, 0], grey = new THREE.Color(0xb9bfc4);
    return (t, dt) => {
      const k = s.step, e = Math.min(1, dt * 3.2); for (let i = 0; i < 4; i++) w[i] += ((i === k ? 1 : 0) - w[i]) * e;
      ROW.forEach((r, j) => r.forEach((_, i) => { const c = src[j][i]; let a = c.r * w[0], b = c.g * w[0], d = c.b * w[0]; for (let q = 1; q < 4; q++) { const m = MX[q]; a += w[q] * clamp(m[0][0] * c.r + m[0][1] * c.g + m[0][2] * c.b); b += w[q] * clamp(m[1][0] * c.r + m[1][1] * c.g + m[1][2] * c.b); d += w[q] * clamp(m[2][0] * c.r + m[2][1] * c.g + m[2][2] * c.b); } balls[j][i].material.color.setRGB(a, b, d); balls[j][i].material.emissive.setRGB(a, b, d); balls[j][i].position.y = 0.52 + (k === 0 ? 0.05 * Math.max(0, Math.sin(t * 2 - i * 0.7)) : 0); }));
      cones.forEach((c, i) => { dim[i] += ((k === i + 1 ? 1 : 0) - dim[i]) * e; c.m.color.setHex(cols[i]).lerp(grey, dim[i]); c.m.emissiveIntensity = (0.16 + 0.1 * Math.sin(t * 3 + i)) * (1 - dim[i]); c.m.opacity = 1 - 0.55 * dim[i]; L[i].set('LMS'[i] + (k === i + 1 ? '：ちがう' : '錐体')); });
      const bad = k === 0 ? -1 : k === 3 ? 1 : 0, p = 1 + 0.015 * Math.sin(t * 4); ring.forEach((o, j) => { o.visible = bad === j && s.st > 0.5; o.scale.set(2.86 * p, 0.72 * p, 1); }); W.show = bad >= 0 && s.st > 0.5; W.at(1.3, LY, bad === 1 ? Z2 : Z1);
    };
  },
});
