// 原核生物の転写と翻訳：解説の3D図解。1枚目＝DNAがほどけて片方の鎖だけが写し取られる／2枚目＝原核と真核で「写す場所」と「訳す場所」がちがう
import { THREE, figure, mat, add } from '../../assets/three/fig3d.js';
const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), UP = V(0, 1, 0), TAU = Math.PI * 2;
const lerp = (a, b, k) => a + (b - a) * k, clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), sm = (a, b, x) => { x = clamp((x - a) / (b - a)); return x * x * (3 - 2 * x); };
const rnd = (seed => () => (seed = (seed * 16807) % 2147483647) / 2147483647)(20261224);
const _m = new THREE.Matrix4(), _q = new THREE.Quaternion(), _d = V(), _c = V(), _s = V(), _k = new THREE.Color();
// たくさんの棒・玉（まとめて1つの部品として描く）
function many(s, geo, n, color, parent, o = {}) {
  const m = new THREE.InstancedMesh(geo, mat(0xffffff, { roughness: 0.45, ...o }), n); m.frustumCulled = false; for (let i = 0; i < n; i++) m.setColorAt(i, _k.set(color)); (parent || s.scene).add(m);
  return { m, color(i, c) { m.setColorAt(i, _k.set(c)); m.instanceColor.needsUpdate = true; }, hide(i) { _m.makeScale(0, 0, 0); m.setMatrixAt(i, _m); }, done() { m.instanceMatrix.needsUpdate = true; } };
}
function rods(s, n, r, color, parent, o) { const g = many(s, new THREE.CylinderGeometry(r, r, 1, 8), n, color, parent, o); g.set = (i, a, b) => { _d.subVectors(b, a); const l = _d.length(); if (l < 1e-4) return g.hide(i); _c.addVectors(a, b).multiplyScalar(0.5); _q.setFromUnitVectors(UP, _d.divideScalar(l)); _m.compose(_c, _q, _s.set(1, l, 1)); g.m.setMatrixAt(i, _m); }; return g; }
function balls(s, n, r, color, parent, o, w = 12, h = 9) { const g = many(s, new THREE.SphereGeometry(r, w, h), n, color, parent, o); g.set = (i, p, k = 1) => { _m.makeScale(k, k, k); _m.setPosition(p); g.m.setMatrixAt(i, _m); }; return g; }
// 1本の鎖（玉と棒でつなぐ）。P＝点の列、count＝いま描く数
function chain(s, n, r, color, parent, w = 12, h = 9, thin = 0.92) { const b = balls(s, n, r, color, parent, {}, w, h), l = rods(s, n, r * thin, color, parent); return { b, l, draw(P, count) { for (let i = 0; i < n; i++) { if (i < count) { b.set(i, P[i]); if (i + 1 < count) l.set(i, P[i], P[i + 1]); else l.hide(i); } else { b.hide(i); l.hide(i); } } b.done(); l.done(); } }; }
// でこぼこのかたまり（酵素・リボソーム）。奥の面はこく、手前の面はうすく
function blob(s, color, sc, { front = 0.2, back = 0.62, bump = 0.1, seed = 1, parent } = {}) {
  const g = new THREE.Group(), geo = new THREE.SphereGeometry(1, 36, 24), p = geo.attributes.position; for (let i = 0; i < p.count; i++) { const x = p.getX(i), y = p.getY(i), z = p.getZ(i), r = 1 + bump * (Math.sin(3.1 * x + seed) * Math.cos(2.7 * y - seed) + 0.7 * Math.sin(4.3 * z + 2 * x + seed * 2)); p.setXYZ(i, x * r * sc[0], y * r * sc[1], z * r * sc[2]); } geo.computeVertexNormals();
  if (back) g.add(new THREE.Mesh(geo, mat(color, { side: THREE.BackSide, transparent: back < 1, opacity: back, depthWrite: false }))); const f = new THREE.Mesh(geo, mat(color, { transparent: front < 1, opacity: front, depthWrite: front >= 1, roughness: 0.35 })); f.renderOrder = 3; g.add(f); g.front = f; (parent || s.scene).add(g); return g;
}
const BASE = { A: 0xe8604f, T: 0xf2c14a, G: 0x52b56a, C: 0x4fa9e8, U: 0xe98ac0 }, PAIR = { A: 'T', T: 'A', G: 'C', C: 'G' }, RNA = { A: 'U', T: 'A', G: 'C', C: 'G' };
const SEQ = Array.from({ length: 64 }, () => 'ATGC'[Math.floor(rnd() * 4)]);                 // 鋳型鎖の塩基（模式）

// ---- 1枚目：転写 ----
figure('fig3d-1', {
  bg: 0x14213a, fog: [11, 26], fov: 30, shadows: false, hemi: 1.7, sunI: 2.3, swing: 0.12, phMin: -0.1,
  cam: { tgt: [-2.6, 0.3, 0], dist: 9.5, th: -0.2, ph: 0.16 }, auto: 8,
  steps: [
    { b: 'つく', note: 'RNAポリメラーゼが、DNAのプロモーター（写し始めの場所）につきます。DNAはまだ二重らせんのままです。', cam: { tgt: [-2.5, 0.45, 0], dist: 9.8, th: -0.2, ph: 0.16 }, sec: 6 },
    { b: 'ほどける', note: 'RNAポリメラーゼの中の所だけ、塩基どうしの手がはなれて、2本の鎖に分かれます。', cam: { tgt: [-3.0, 0.2, 0], dist: 7.9, th: 0.06, ph: 0.1 }, sec: 6 },
    { b: '写し取る', note: '下の鋳型鎖にだけ、相手の合うRNAの部品が並びます（AにはU、TにはA、GにはC、CにはG）。mRNAは右の端で1つずつのびます。', cam: { tgt: [-1.0, 0.3, 0], dist: 8.2, th: 0.06, ph: 0.1 }, sec: 9 },
    { b: 'うしろで閉じる', note: 'RNAポリメラーゼが通りすぎた所は、また二重らせんにもどります。できたmRNAは、先にできた5′端の側から外へ出ていきます。', cam: { tgt: [1.7, 0.5, 0], dist: 11.6, th: -0.1, ph: 0.16 }, sec: 9 },
  ],
  build(s) {
    const N = 64, D = 0.21, R = 0.62, X = i => (i - 31.5) * D, W = TAU / 10.5, OFF = 2.5;
    const mk = () => Array.from({ length: N }, () => V()), code = mk(), temp = mk(), rna = mk(), a = V(), b = V();
    const cC = chain(s, N, 0.115, 0xa9bedd), cT = chain(s, N, 0.115, 0x3f8fe8), cR = chain(s, N, 0.12, 0xff8a2b), bC = rods(s, N, 0.055, 0xffffff), bT = rods(s, N, 0.055, 0xffffff), bR = rods(s, N, 0.055, 0xffffff);
    SEQ.forEach((q, i) => { bT.color(i, BASE[q]); bC.color(i, BASE[PAIR[q]]); });
    const pol = blob(s, 0x9a6be0, [1.95, 1.5, 1.35], { front: 0.17, back: 0.5, seed: 2 });
    const pro = new THREE.Mesh(new THREE.CylinderGeometry(0.86, 0.86, 1.5, 36, 1, true), mat(0x57c878, { transparent: true, opacity: 0.22, side: THREE.DoubleSide, depthWrite: false })); pro.rotation.z = Math.PI / 2; pro.position.x = X(15.5); s.scene.add(pro);
    // まわりにただようRNAの部品
    const NF = 16, fr = Array.from({ length: NF }, () => [rnd() * 9 - 2.5, rnd() * 3.6 - 1.2, rnd() * 2.6 - 2.4, rnd() * 6]), fB = balls(s, NF, 0.115, 0xff8a2b), fL = rods(s, NF, 0.055, 0xffffff); fr.forEach((q, i) => fL.color(i, BASE['AUGC'[i % 4]]));
    const LP = s.label('RNAポリメラーゼ', [0, 0, 0], { acc: true }), LT = s.label('鋳型鎖（写される側）', [0, 0, 0]), LC = s.label('もう一方の鎖', [0, 0, 0]), L5 = s.label('5′端（先にできた側）', [0, 0, 0]), L3 = s.label('3′端（のびる側）', [0, 0, 0]), LM = s.label('mRNA', [0, 0, 0], { pri: 1 }), LQ = s.label('プロモーター', [X(12), -1.25, 0]);
    let P0 = 20, op = 0;
    return (t, dt) => {
      const st = s.st, k = s.step; let p, n, open, lift = 0;
      if (k === 0) { p = 20; n = 0; open = 0; lift = 1 - sm(0.2, 2.2, st); }
      else if (k === 1) { p = 20; n = 0; open = sm(0.3, 2.2, st); }
      else if (k === 2) { const u = st % 13; p = 25 + Math.min(14, u * 1.75); n = p - 19; open = 1; }
      else { const u = st % 13; p = 39 + Math.min(18, u * 2.6); n = p - 19; open = 1; }
      P0 += (p - P0) * (Math.abs(p - P0) > 6 ? 1 : Math.min(1, dt * 9)); op += (open - op) * Math.min(1, dt * 7); p = P0; const xa = X(p);
      for (let i = 0; i < N; i++) {
        const d = i - p, w = op * sm(-13, -9.5, d) * (1 - sm(1.2, 4.2, d)), th = i * W;
        code[i].set(X(i), lerp(R * Math.cos(th), 1.02, w), lerp(R * Math.sin(th), -0.35, w)); temp[i].set(X(i), lerp(R * Math.cos(th + OFF), -0.62, w), lerp(R * Math.sin(th + OFF), 0.1, w));
        a.addVectors(code[i], temp[i]).multiplyScalar(0.5); b.copy(code[i]); b.y -= 0.36; bC.set(i, code[i], b.lerp(a, 1 - w)); b.copy(temp[i]); b.y += 0.36; bT.set(i, temp[i], b.lerp(a, 1 - w));
      }
      cC.draw(code, N); cT.draw(temp, N); bC.done(); bT.done();
      const c = Math.max(0, Math.floor(n)), frac = n - c;
      for (let j = 0; j < N; j++) {
        if (j >= c) { bR.hide(j); continue; }
        const i = 20 + j, e = p - i, q = Math.max(0, e - 8.5) * D, out = sm(0, 1.3, q);                          // e＝のびる端から数えた距離。8〜9個は鋳型鎖と対になり、その先は外へ
        rna[j].set(X(i) + q * 0.12, 0.13 + 1.55 * sm(0.1, 2.6, q) + 0.2 * Math.sin(q * 1.5 - t * 1.1) * sm(1, 3, q), 0.1 + 1.0 * out + 0.22 * Math.cos(q * 1.2 - t * 0.9) * out);
        b.copy(rna[j]); b.y -= 0.36; if (out > 0) { b.y += 0.68 * out; b.z += 0.08 * out; } bR.set(j, rna[j], b); if (SEQ[i]) bR.color(j, BASE[RNA[SEQ[i]]]);
      }
      if (c > 0 && c < N) { const j = c - 1, f = 1 - sm(0, 0.7, frac); rna[j].x += f * 1.0; rna[j].y += f * 0.5; rna[j].z += f * 0.9; b.copy(rna[j]); b.y -= 0.36; bR.set(j, rna[j], b); }
      cR.draw(rna, c); bR.done();
      pol.position.set(xa - 0.95, 0.2 + lift * 2.4, lift * 0.6); pol.rotation.set(0.04 * Math.sin(t * 0.9), 0, 0.03 * Math.sin(t * 1.3)); const br = 1 + 0.012 * Math.sin(t * 3); pol.scale.set(br, 1 / br, br);
      for (let i = 0; i < NF; i++) { const q = fr[i]; a.set(q[0] + 0.4 * Math.sin(t * 0.4 + q[3]), q[1] + 0.35 * Math.sin(t * 0.5 + q[3] * 2), q[2]); b.set(Math.sin(t * 0.7 + q[3]), Math.cos(t * 0.7 + q[3]), 0.2).multiplyScalar(0.36).add(a); if (k < 1) { fB.hide(i); fL.hide(i); } else { fB.set(i, a); fL.set(i, a, b); } } fB.done(); fL.done();
      LP.at(pol.position.x, pol.position.y + 1.6, 0); LC.show = LT.show = k === 1 || k === 2; LC.at(xa - 1.9, 1.25, -0.3); LT.at(xa + (k === 1 ? 1.0 : 0.6), -1.35, 0.1);
      L5.show = k === 3; LM.show = k === 2 && c > 6; L3.show = k === 2; if (c > 1) { L5.at(rna[0].x, rna[0].y + 0.15, rna[0].z); LM.at(rna[Math.max(0, c - 17)].x, rna[Math.max(0, c - 17)].y + 0.1, rna[0].z); } L3.at(xa + 0.95, 0.35, 0.3); LQ.show = k < 2; pro.visible = k < 2;
    };
  },
});

// ---- 2枚目：原核生物と真核生物 ----
figure('fig3d-2', {
  bg: 0xe6f0ea, fog: [16, 34], fov: 30, shadows: false, hemi: 1.75, sunI: 2.1, swing: 0.1, phMin: -0.1,
  cam: { tgt: [0, 0.3, 0], dist: 11.5, th: 0.1, ph: 0.14 }, auto: 9,
  steps: [
    { b: '原核生物', note: '核膜がないので、mRNAがまだのびている途中でも、リボソームがすぐについてタンパク質をつくり始めます。', cam: { tgt: [0.1, 0.2, 0], dist: 11.6, th: 0.08, ph: 0.12 }, sec: 12 },
    { b: '真核①写す', note: '写し取るのは核の中。リボソームは核の外にいるので、まだ翻訳は始まりません。できたRNAは、ここで加工（スプライシングなど）も受けます。', cam: { tgt: [-1.6, 0.35, 0], dist: 11.0, th: 0.16, ph: 0.14 }, sec: 10 },
    { b: '真核②訳す', note: 'できあがったmRNAは、核膜孔を通って核の外へ出ます。そこで初めて、リボソームがついて翻訳されます。', cam: { tgt: [1.9, 0.1, 0], dist: 11.9, th: 0.04, ph: 0.12 }, sec: 12 },
  ],
  build(s) {
    const AA = [0xe8604f, 0xf2b632, 0x52b56a, 0x4fa9e8, 0xb57be0, 0xf08a5d, 0x57c5b6], a = V(), b = V();
    const helix = (g, x0, x1, y) => { const n = Math.round((x1 - x0) / 0.17), P = [[], []]; for (let i = 0; i <= n; i++) for (const q of [0, 1]) { const th = i * 0.6 + q * 2.5; P[q].push(V(x0 + i * 0.17, y + 0.36 * Math.cos(th), 0.36 * Math.sin(th))); } const c0 = chain(s, n + 1, 0.075, 0x2f5c9c, g, 7, 5), c1 = chain(s, n + 1, 0.075, 0x3f8fe8, g, 7, 5), r = rods(s, n + 1, 0.035, 0xc6d6e6, g); c0.draw(P[0], n + 1); c1.draw(P[1], n + 1); P[0].forEach((p, i) => r.set(i, p, P[1][i])); r.done(); };
    const ribo = g => { const o = new THREE.Group(); blob(s, 0xb07a45, [0.6, 0.46, 0.52], { front: 1, back: 0, seed: 3, bump: 0.07, parent: o }).position.y = -0.34; blob(s, 0xd2a066, [0.52, 0.27, 0.46], { front: 1, back: 0, seed: 5, bump: 0.07, parent: o }).position.y = 0.3; g.add(o); return o; };
    // タンパク質の鎖（どのリボソームも同じ順番＝同じ色の並び）
    const NB = 26, coil = Array.from({ length: NB }, (_, i) => V(0.34 * Math.sin(i * 0.95) + 0.08 * i * Math.sin(i * 0.2), -0.78 - i * 0.062 - 0.12 * Math.cos(i * 0.95), 0.34 * Math.cos(i * 0.95) * (0.6 + 0.4 * Math.sin(i))));
    const prot = g => { const c = chain(s, NB, 0.115, 0xffffff, g, 10, 7, 0.4), P = Array.from({ length: NB }, () => V()); return (o, n, t) => { n = clamp(Math.floor(n), 0, NB); for (let j = 0; j < n; j++) { const q = coil[n - 1 - j]; P[j].set(o.position.x + q.x, o.position.y + q.y, o.position.z + q.z + 0.05 * Math.sin(t * 1.4 + j * 0.5)); c.b.color(j, AA[(j * 5 + (j >> 2)) % 7]); c.l.color(j, 0xd9c7b0); } c.draw(P, n); }; };
    const G1 = new THREE.Group(), G2 = new THREE.Group(); s.scene.add(G1, G2);
    // 原核
    helix(G1, -6.8, 6.8, 2.05); const p1 = blob(s, 0x9a6be0, [0.8, 0.68, 0.66], { front: 0.72, back: 0.5, seed: 2, parent: G1 }); const NM = 60, m1 = chain(s, NM, 0.085, 0xff8a2b, G1, 8, 6), M1 = Array.from({ length: NM }, () => V());
    const R1 = [0, 1, 2, 3].map(() => ribo(G1)), Q1 = R1.map(() => prot(G1));
    const hang = (xr, q, t, o) => o.set(xr - 0.25 - q * 0.86, 1.75 - 1.75 * sm(0, 2.4, q) - 0.05 * q + 0.09 * Math.sin(q * 1.5 + t * 0.8), 0.45 * sm(0, 1.4, q) + 0.12 * Math.cos(q * 1.1 + t * 0.6));
    // 真核：核膜（手前を切り取って中を見せる）
    const NC = V(-3.3, 0.45, 0), NR = 3.15, env = mat(0x8f86c9, { side: THREE.DoubleSide, transparent: true, opacity: 0.42, depthWrite: false });
    for (const r of [NR, NR + 0.2]) { const e = new THREE.Mesh(new THREE.SphereGeometry(r, 56, 40, Math.PI, Math.PI), env); e.position.copy(NC); G2.add(e); }
    const gap = 0.13; for (const r of [NR, NR + 0.2]) { const e = new THREE.Mesh(new THREE.TorusGeometry(r, 0.055, 10, 90, TAU - gap * 2), mat(0x6f65b5)); e.position.copy(NC); e.rotation.z = gap; G2.add(e); }
    const pore = (dir, big) => { const e = new THREE.Mesh(new THREE.TorusGeometry(big ? 0.4 : 0.24, big ? 0.12 : 0.08, 12, 28), mat(0xe7a93c, { roughness: 0.4 })); e.position.copy(dir).multiplyScalar(NR + 0.1).add(NC); e.quaternion.setFromUnitVectors(V(0, 0, 1), dir); G2.add(e); };
    pore(V(1, 0, 0), true); for (const [x, y, z] of [[0.6, 0.6, -0.55], [-0.5, 0.65, -0.6], [0.1, 0.2, -1], [0.62, -0.45, -0.65], [-0.75, -0.1, -0.65], [-0.3, -0.7, -0.65]]) pore(V(x, y, z).normalize());
    helix(G2, -5.6, -0.95, 1.75); const p2 = blob(s, 0x9a6be0, [0.7, 0.6, 0.58], { front: 0.72, back: 0.5, seed: 2, parent: G2 }); const NE = 40, m2 = chain(s, NE, 0.085, 0xff8a2b, G2, 8, 6), M2 = Array.from({ length: NE }, () => V());
    const path = new THREE.CatmullRomCurve3([[-5.4, -0.6, 0.2], [-4.4, -0.2, 0.3], [-3.2, -0.6, 0.2], [-1.6, 0.2, 0.05], [-0.15, 0.45, 0], [1.2, 0.5, 0.1], [2.6, 0.2, 0.2], [4.0, 0.42, 0.1], [5.4, 0.15, 0.1], [6.6, 0.35, 0]].map(p => V(...p))), PL = path.getLength();
    const R2 = [0, 1, 2].map(() => ribo(G2)), Q2 = R2.map(() => prot(G2)), home = [V(1.4, 1.9, -0.3), V(3.2, 2.1, -0.6), V(4.9, 1.8, -0.4)];
    const lab = { d1: s.label('DNA', [-4.6, 2.75, 0]), pol: s.label('RNAポリメラーゼ', [0, 0, 0]), m: s.label('mRNA', [0, 0, 0], { acc: true }), r: s.label('リボソーム', [0, 0, 0]), pr: s.label('できていくタンパク質', [0, 0, 0]), nu: s.label('核（核膜で囲まれた部屋）', [-3.3, 3.75, 0]), po: s.label('核膜孔', [-0.05, -0.15, 0]) };
    return t => {
      const k = s.step, st = s.st; G1.visible = k === 0; G2.visible = k > 0;
      if (k === 0) {
        const u = Math.min(9.9, (st % 13) * 0.95 + 2.9), L = u * 0.98, xr = -3.7 + u * 0.72; p1.position.set(xr, 2.05, 0);
        for (let i = 0; i < NM; i++) hang(xr, L * i / (NM - 1), t, M1[i]); m1.draw(M1, NM);
        R1.forEach((r, i) => { const q = 1.7 + i * 1.85, on = sm(0, 0.7, L - q - 0.25); r.visible = on > 0; hang(xr, Math.min(L, q), t, a); r.position.copy(a); r.position.y += (1 - on) * -1.3; r.position.z += (1 - on) * 1.2; r.scale.setScalar(0.6 + 0.4 * on); Q1[i](r, on > 0.98 ? (L - q - 0.6) * 4.4 : 0, t); });
        lab.pol.at(xr, 2.75, 0); hang(xr, 0.9, t, b); lab.m.at(b.x + 1.25, b.y - 0.55, b.z); lab.r.at(R1[0].position.x - 1.15, R1[0].position.y + 0.42, 0.4); lab.pr.at(R1[0].position.x + 0.7, -2.25, 0.4);
      } else {
        const u = k === 1 ? sm(0, 1, Math.min(1, st / 5)) : 1, xr = -5.1 + u * 3.1; p2.position.set(xr, 1.75, 0); p2.visible = true;
        const L = 0.4 + u * 4.0, go = k === 2 ? sm(0, 1, st / 0.8) : 0, sl = k === 2 ? sm(0.1, 3.0, st) : 0, off = lerp(0, PL - 5.7, sl);
        for (let i = 0; i < NE; i++) { const q = L * i / (NE - 1); a.set(xr - 0.2 - q * 0.62, 1.45 - 1.7 * sm(0, 1.8, q) + 0.12 * Math.sin(q * 2 + t), 0.35 + 0.12 * Math.cos(q * 1.7 + t)); if (go > 0) { path.getPointAt(clamp((off + 4.4 * i / (NE - 1)) / PL), b); b.y += 0.06 * Math.sin(i * 0.4 + t); a.lerp(b, go); } M2[i].copy(a); } m2.draw(M2, NE);
        // リボソームは 5′端（右はし）についてから 3′端（左）へ進む
        R2.forEach((r, i) => { const s0 = 2.7 + i * 1.6, on = k === 2 ? sm(s0, s0 + 0.8, st) : 0, tr = Math.max(0, Math.min(3.7 - i * 1.3, (st - s0 - 0.8) * 0.82)), j = clamp(Math.round((1 - (0.25 + tr) / 4.4) * (NE - 1)), 0, NE - 1); b.copy(M2[j]); a.copy(home[i]); a.y += 0.12 * Math.sin(t * 0.8 + i); r.position.copy(a.lerp(b, on)); Q2[i](r, on >= 1 ? 1 + tr * 6 : 0, t); });
        lab.pol.at(xr, 2.35, 0); const mid = M2[k === 1 ? Math.min(NE - 1, 26) : 8]; lab.m.at(mid.x, mid.y - (k === 1 ? 0.75 : 0.05), mid.z); lab.r.at(R2[1].position.x + 0.1, R2[1].position.y + 0.6, 0); lab.pr.at(R2[0].position.x, -2.1, 0.3);
      }
      lab.d1.show = k === 0; lab.nu.show = k > 0; lab.po.show = k > 0; lab.pol.show = k < 2; lab.pr.show = (k === 0 && st % 13 > 2) || (k === 2 && st > 5.5); lab.r.show = k === 0 ? st % 13 > 0.4 : true;
    };
  },
});
