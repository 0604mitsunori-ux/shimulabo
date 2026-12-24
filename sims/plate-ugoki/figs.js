// プレートの動き：解説の3D図解（①海溝型地震のしくみ ②海嶺から海溝へ：プレートの一生 ③マグマのできる深さと火山のならび）
import { THREE, figure, add, mat, flow } from '../../assets/three/fig3d.js';
import { arrow } from '../../assets/three/anim3d.js';
import { house, tree } from '../../assets/three/kit3d.js';
const cl = x => Math.max(0, Math.min(1, x)), mix = (a, b, k) => a + (b - a) * k, sm = x => { x = cl(x); return x * x * (3 - 2 * x); };
// 上の面と下の面の高さを関数で決める「厚い板」（断面が手前に見える）。update() で形を変えられる
function slab(s, { x0, x1, d, n = 60, top, bot, mats }) {
  const g = new THREE.BufferGeometry(), P = [], I = [[], [], []], w = d / 2; const q = (a, b, c, e, m) => I[m].push(a, b, c, a, c, e);
  // 点の並び：前上・前下・後上・後下（面ごとに別の点を持たせて、角をはっきり見せる）
  const F = [['t', w], ['b', w], ['t', -w], ['t', w], ['b', -w], ['t', -w], ['b', w], ['b', -w]]; const N = n + 1; for (let f = 0; f < 8; f++) for (let i = 0; i < N; i++) P.push(0, 0, 0);
  for (let i = 0; i < n; i++) { const a = f => f * N + i, b = f => f * N + i + 1; q(a(1), b(1), b(0), a(0), 1); q(a(3), b(3), b(2), a(2), 0); q(a(5), b(5), b(4), a(4), 1); q(a(7), b(7), b(6), a(6), 2); }
  const e0 = P.length / 3; for (let k = 0; k < 8; k++) P.push(0, 0, 0); q(e0 + 1, e0, e0 + 2, e0 + 3, 1); q(e0 + 4, e0 + 5, e0 + 7, e0 + 6, 1);
  g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(P), 3)); const idx = I.flat(); g.setIndex(idx); let o = 0; I.forEach((a, k) => { g.addGroup(o, a.length, k); o += a.length; });
  const m = new THREE.Mesh(g, mats); m.castShadow = m.receiveShadow = true; m.frustumCulled = false; s.scene.add(m);
  m.userData.update = () => { const p = g.attributes.position; for (let f = 0; f < 8; f++) for (let i = 0; i < N; i++) { const x = mix(x0, x1, i / n); p.setXYZ(f * N + i, x, F[f][0] === 't' ? top(x) : bot(x), F[f][1]); } [[x0, 't', w], [x0, 'b', w], [x0, 't', -w], [x0, 'b', -w], [x1, 't', w], [x1, 'b', w], [x1, 't', -w], [x1, 'b', -w]].forEach(([x, k, z], i) => p.setXYZ(e0 + i, x, k === 't' ? top(x) : bot(x), z)); p.needsUpdate = true; g.computeVertexNormals(); };
  m.userData.update(); return m;
}
const DS = { side: THREE.DoubleSide };
const OCE = [mat(0x5d7f93, DS), mat(0x4a6a7d, DS), mat(0x3d5868, DS)], LAND = [mat(0x8fae72, DS), mat(0xb98f63, DS), mat(0x9a7550, DS)], MAN = [mat(0xd98a5a, DS), mat(0xcf7a4c, DS), mat(0xb5653b, DS)];
// 海洋プレートの上の面（右から来て、x=1 あたりで左下へ沈む）
const sub = x => x > 1.2 ? 0 : -0.62 * Math.pow(1.2 - x, 1.28) * sm((1.2 - x) / 1.6 + 0.35);

// ① 海溝型地震：引きずりこまれる → ひずみがたまる → はね上がる → 津波
figure('fig3d-1', {
  bg: 0xdcebf2, size: 8, fov: 30, swing: 0.08, phMin: 0, cam: { tgt: [0, -0.7, 0], dist: 13.4, th: 0.26, ph: 0.24 }, auto: 7,
  steps: [
    { b: '沈みこむ', note: '海のプレートが、陸のプレートの下へゆっくり沈みこんでいます。' },
    { b: 'ひずむ', note: '境目がくっついているので、陸のプレートの先もいっしょに引きずりこまれ、ひずみがたまっていきます。' },
    { b: '地震', note: 'たえられなくなると、陸のプレートの先がはね上がります。これが海溝型地震です。' },
    { b: '津波', note: '海底がもち上がると、その上の海水全体がもち上げられ、津波になって両側へ広がります。' },
  ],
  build(s) {
    const D = 3.4, X = 5.2; let bend = 0, t0 = 0;                               // bend：先が引きずりこまれた量（1＝いちばん下）
    const land = x => 0.98 - 1.02 * sm((x + 1.3) / 2.5), tip = x => sm((x + 2.4) / 3.4), dz = x => -0.62 * bend * tip(x) + 0.16 * bend * Math.exp(-(((x + 2.3) / 0.9) ** 2));
    const oce = slab(s, { x0: -X, x1: X, d: D, n: 90, top: x => sub(x) - 0.04, bot: x => sub(x) - 0.85, mats: OCE });
    const wedge = slab(s, { x0: -X, x1: -0.8, d: D - 0.02, n: 40, top: x => Math.max(-2, sub(x)), bot: x => sub(x) - 0.01, mats: MAN }); wedge.castShadow = false;
    const lp = slab(s, { x0: -X, x1: 1.12, d: D, n: 80, top: x => Math.max(land(x) + dz(x), sub(x) + 0.02), bot: x => Math.max(sub(x), -2.0 + 0.0 * x), mats: LAND });
    // 海の水（上の面は波の形）
    const wave = { a: 0, r: 0 }, sea = x => 0.62 + wave.a * (Math.exp(-(((x - 0.35 - wave.r) / 0.55) ** 2)) + (1 - 0.8 * sm((wave.r - 0.7) / 0.7)) * Math.exp(-(((x - 0.35 + wave.r) / 0.5) ** 2))) * (wave.r < 0.05 ? 0.5 : 1);
    const wm = o => mat(0x3f9fd0, { transparent: true, opacity: o, roughness: 0.15, depthWrite: false, side: THREE.DoubleSide }); const seabed = x => x < 1.12 ? Math.max(land(x) + dz(x), sub(x)) : sub(x), wat = slab(s, { x0: -1.05, x1: X, d: D - 0.02, n: 90, top: x => { const b = seabed(x), h = sea(x); return h > b ? h : b - 0.08; }, bot: x => { const b = seabed(x); return sea(x) > b ? b - 0.005 : b - 0.08; }, mats: [wm(0.62), wm(0.4), wm(0.1)] }); wat.castShadow = false;
    const town = new THREE.Group(); s.scene.add(town); for (const [x, z, k] of [[-3.1, 0.6, 0.34], [-3.7, -0.5, 0.3], [-2.6, -0.8, 0.28]]) { const h = house({ s: k }); h.position.set(x, 0.96, z); h.rotation.y = 0.4; town.add(h); } for (const [x, z] of [[-4.4, 0.7], [-4.6, -0.4], [-3.4, 1.2], [-2.2, 0.9]]) { const h = tree({ h: 0.6 }); h.position.set(x, 0.95, z); town.add(h); }
    // 沈みこむプレートのしるし（流れる矢印）と、くっついている境目
    const ar = Array.from({ length: 3 }, () => { const a = arrow(0xffffff, 0.06); s.scene.add(a); return a; }), pull = arrow(0xf1b52c, 0.09), pop = arrow(0xd6352b, 0.13); s.scene.add(pull, pop);
    const lock = new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3([1.0, 0.5, 0, -0.5, -1, -1.4].map(x => new THREE.Vector3(x, sub(x) - 0.01, D / 2 + 0.03))), 40, 0.06, 10), new THREE.MeshBasicMaterial({ color: 0xffc23a, toneMapped: false })); s.scene.add(lock);
    s.label('陸のプレート', [-3.9, -0.55, D / 2]); s.label('海のプレート', [3.7, -0.75, D / 2]); s.label('海溝', [1.4, 0.95, 0], {}); const lk = s.label('境目がくっつく', [-0.5, -1.55, D / 2], { acc: true }), lz = s.label('津波', [0.3, 2.0, 0], { acc: true }), lh = s.label('先がはね上がる', [0.2, 1.75, 0], { acc: true });
    let q = -1; const upd = () => { lp.userData.update(); wat.userData.update(); };
    s.onStep = i => { t0 = 0; if (i < 2) { wave.a = 0; wave.r = 0; } if (i === 0) bend = 0.0; if (i === 1) bend = Math.min(bend, 0.15); if (i === 2) bend = 1; if (i === 3) { bend = 0; wave.a = 0.75; wave.r = 0; } upd(); };
    return (t, dt) => {
      const i = s.step, u = s.st; if (i === 0) bend = 0.15 * sm(u / 6); if (i === 1) bend = mix(0.15, 1, sm(u / 2.2)); if (i === 2) { const v = u - 0.9; bend = v < 0 ? 1 : Math.exp(-v * 5) * Math.cos(v * 13) * (v < 0.5 ? 1 : 0.6); wave.a = v < 0 ? 0 : 0.75 * sm(v / 0.5); wave.r = 0; } if (i === 3) { bend = 0; const v = (u % 4.5); wave.a = 0.75 * (v < 3.6 ? 1 : 1 - sm((v - 3.6) / 0.9)); wave.r = v * 0.45; }
      if (dt || q !== i) upd(); q = i; const shake = i === 2 && u > 0.9 && u < 2.6 ? 0.05 * Math.sin(t * 55) * (1 - (u - 0.9) / 1.7) : 0; lp.position.x = town.position.x = shake;
      ar.forEach((a, k) => { const m = i < 2 ? ((k / 3 + t * 0.11) % 1) : k / 3 + 0.1, x = mix(4.6, -2.2, m); a.set([x, sub(x) - 0.42, D / 2 + 0.12], [x - 0.62, sub(x - 0.62) - 0.42, D / 2 + 0.12]); a.visible = i < 2; });
      pull.visible = i === 1; if (i === 1) { pull.set([0.5, 0.95, D / 2 + 0.2], [0.05, -0.15, D / 2 + 0.2]); pull.grow(0.6 + 0.4 * Math.sin(t * 4) ** 2); } pop.visible = i === 2 && u > 0.9; if (pop.visible) { pop.set([0.35, -0.1, D / 2 + 0.2], [0.05, 1.35, D / 2 + 0.2]); pop.grow(sm((u - 0.9) / 0.35)); }
      lock.visible = i === 1 || (i === 2 && u < 0.9); lk.show = i === 1; lh.show = i === 2 && u > 0.9; lz.show = i === 3;
    };
  },
});

// ② 沈みこむ深さとマグマ・火山のならび（震源は沈みこむほど深い）
figure('fig3d-2', {
  bg: 0xe3ebe6, size: 9, fov: 30, swing: 0.1, phMin: 0, cam: { tgt: [0, -1.15, 0], dist: 15.2, th: 0.3, ph: 0.36 }, auto: 7,
  steps: [
    { b: '水が出る', note: '沈みこんだ海のプレートが深さ約100kmに達すると、プレートから水がしぼり出されます。' },
    { b: 'マグマ', note: 'その水のはたらきで、上のマントルの一部がとけてマグマになり、上へのぼって火山をつくります。' },
    { b: '火山の列', note: '深さ約100kmになる場所は、海溝とほぼ平行な線になります。だから火山も、海溝と平行にならびます。', cam: { tgt: [0, -0.6, 0], dist: 14.8, th: 0.42, ph: 0.78 } },
    { b: '震源', note: '地震の起こる場所は、海溝の近くで浅く、大陸側へ行くほど深くなります。', cam: { tgt: [0, -1.4, 0], dist: 15.2, th: 0.1, ph: 0.2 } },
  ],
  build(s) {
    const D = 4.6, X = 5.6, S = x => x > 2.6 ? 0 : -0.5 * Math.pow(2.6 - x, 1.22) * sm((2.6 - x) / 1.4 + 0.3), xv = -1.6, land = x => 0.55 - 0.57 * sm((x - 0.9) / 1.7) + 0;   // xv：深さ100kmの真上
    slab(s, { x0: -X, x1: X, d: D, n: 90, top: x => S(x) - 0.03, bot: x => S(x) - 0.62, mats: OCE });
    const wedge = slab(s, { x0: -X, x1: 1.1, d: D, n: 60, top: x => Math.max(-0.75, S(x)), bot: x => S(x) - 0.01, mats: MAN }); wedge.castShadow = wedge.receiveShadow = false;
    slab(s, { x0: -X, x1: 2.55, d: D, n: 80, top: x => Math.max(land(x), S(x) + 0.02), bot: x => Math.max(-0.75, S(x)), mats: LAND });
    const wm = o => mat(0x3f9fd0, { transparent: true, opacity: o, roughness: 0.15, depthWrite: false, side: THREE.DoubleSide }), bed = x => x < 2.55 ? Math.max(land(x), S(x)) : S(x); slab(s, { x0: 1.55, x1: X, d: D - 0.02, n: 50, top: x => Math.max(0.36, bed(x)), bot: bed, mats: [wm(0.6), wm(0.4), wm(0.1)] }).castShadow = false;
    // 火山 3つ（海溝と平行にならぶ）とマグマだまり
    const cone = (() => { const p = []; for (let i = 0; i <= 14; i++) { const k = i / 14; p.push(new THREE.Vector2(0.13 + 0.82 * Math.pow(1 - k, 1.7), k * 1.05)); } p.push(new THREE.Vector2(0.05, 0.96)); return new THREE.LatheGeometry(p, 40); })(), glow = new THREE.MeshBasicMaterial({ color: 0xff6a2a, toneMapped: false }), Z = [1.5, 0, -1.5];
    const vol = Z.map((z, i) => { const v = add(s, cone, mat(0x7d6a5c, { roughness: 0.95, side: THREE.DoubleSide }), [xv, 0.5, z]); v.scale.setScalar(i === 0 ? 1 : 0.88); const c = new THREE.Mesh(new THREE.SphereGeometry(0.12, 14, 10), glow); c.position.set(xv, 0.5 + 0.98 * v.scale.y, z); s.scene.add(c); return { v, c }; });
    const cham = new THREE.Mesh(new THREE.SphereGeometry(0.34, 24, 16), glow); cham.scale.set(1.3, 0.6, 1); cham.position.set(xv, -0.25, D / 2 - 0.12); s.scene.add(cham);
    const y1 = S(xv), W = flow(s, [[xv + 0.35, S(xv + 0.35), D / 2 + 0.05], [xv + 0.15, y1 + 0.35, D / 2 + 0.05], [xv + 0.02, y1 + 0.85, D / 2 + 0.05]], { n: 16, color: 0x4fc3ff, size: 0.075, speed: 0.22, spread: 0.36, glow: true });
    const G = flow(s, [[xv + 0.02, y1 + 0.95, D / 2 + 0.05], [xv, -0.9, D / 2 + 0.05], [xv, -0.25, D / 2 + 0.05], [xv, 0.6, D / 2 - 0.4], [xv, 1.45, 1.5]], { n: 26, color: 0xff6a2a, size: 0.095, speed: 0.13, spread: 0.12, glow: true });
    const smoke = Z.map(z => flow(s, [[xv, 1.55, z], [xv - 0.15, 2.0, z], [xv - 0.6, 2.45, z]], { n: 9, color: 0xbfc4c8, size: 0.13, speed: 0.12, spread: 0.12 }));
    // 平行な2本の線：海溝と火山の列
    const ln = (x, y, c) => { const m = new THREE.Mesh(new THREE.CylinderGeometry(0.055, 0.055, D, 10), new THREE.MeshBasicMaterial({ color: c, toneMapped: false })); m.rotation.x = Math.PI / 2; m.position.set(x, y, 0); s.scene.add(m); return m; }, tr = ln(2.6, 0.42, 0x1f5fa8), fr = ln(xv + 0.95, 0.6, 0xd6352b), dp = ln(xv, y1, 0xffc23a);
    // 震源の点
    const Q = [], qm = new THREE.InstancedMesh(new THREE.SphereGeometry(0.085, 12, 9), new THREE.MeshBasicMaterial({ toneMapped: false }), 60), M = new THREE.Matrix4(), c = new THREE.Color(); for (let i = 0; i < 60; i++) { const u = (i * 0.618) % 1, sh = i % 7 === 0, x = sh ? -4.6 + u * 4 : 2.3 - u * 7; Q.push([x, sh ? 0.12 - u * 0.4 : S(x) - 0.05 - (i % 3) * 0.14, D / 2 + 0.04 - (i % 4) * 0.02]); qm.setColorAt(i, c.set(sh ? 0xf4d03f : x > 0.4 ? 0xff8c2e : 0xa86be0)); } qm.frustumCulled = false; s.scene.add(qm);
    s.label('海溝', [2.6, 0.85, 0]); const lw = s.label('水', [xv + 1.0, y1 + 0.75, D / 2], { acc: true }), lm = s.label('マグマ', [xv + 0.75, -1.1, D / 2], { acc: true }), l1 = s.label('深さ約100km', [xv + 0.35, y1 - 1.35, D / 2]), lf = s.label('火山の列', [xv - 0.1, 2.0, 0], { acc: true }), ls = s.label('浅い', [2.0, -0.85, D / 2], { acc: true }), ld = s.label('深い', [-4.5, -4.4, D / 2], { acc: true });
    const op = [LAND, OCE]; let mg = 0;
    return (t, dt) => {
      const i = s.step; mg += ((i === 1 || i === 2 ? 1 : 0) - mg) * Math.min(1, dt * 1.6 + (dt ? 0 : 1)); W.on = i < 2; W.mesh.visible = i < 2; G.on = mg > 0.05 && i < 3; G.mesh.visible = G.on; G.k = Math.max(0.05, mg); cham.visible = mg > 0.05; cham.scale.set(1.3 * mg, 0.6 * mg * (1 + 0.06 * Math.sin(t * 3)), mg); vol.forEach(v => { v.c.visible = mg > 0.3; }); smoke.forEach(k => { k.on = mg > 0.5; k.mesh.visible = k.on; });
      tr.visible = fr.visible = i === 2; dp.visible = i === 2 || i === 0; for (let k = 0; k < 60; k++) { const z = i === 3 ? cl(s.st * 14 - k * 0.45) * (1 + 0.25 * Math.max(0, Math.sin(t * 2.4 + k * 1.7))) : 0.0001; M.makeScale(z, z, z); M.setPosition(...Q[k]); qm.setMatrixAt(k, M); } qm.instanceMatrix.needsUpdate = true; qm.visible = i === 3;
      lw.show = i === 0; l1.show = i === 0 || i === 2; lm.show = i === 1; lf.show = i === 2; ls.show = ld.show = i === 3;
    };
  },
});
