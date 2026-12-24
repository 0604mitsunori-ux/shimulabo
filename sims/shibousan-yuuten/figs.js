// 脂肪酸の構造と融点：解説の3D図解。1枚目＝結合の長さと角度から組み立てた3つの脂肪酸の形／2枚目＝まっすぐな鎖と折れ曲がった鎖の並び方と、融けるようす
import { THREE, figure, mat, ground } from '../../assets/three/fig3d.js';
const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), UP = V(0, 1, 0), RAD = Math.PI / 180;
const lerp = (a, b, k) => a + (b - a) * k, clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), sm = (a, b, x) => { x = clamp((x - a) / (b - a)); return x * x * (3 - 2 * x); };
const rnd = (seed => () => (seed = (seed * 16807) % 2147483647) / 2147483647)(1811);
const _m = new THREE.Matrix4(), _q = new THREE.Quaternion(), _d = V(), _c = V(), _s = V(), _k = new THREE.Color();
function many(s, geo, n, color, o = {}) { const m = new THREE.InstancedMesh(geo, mat(0xffffff, { roughness: 0.38, ...o }), n); m.frustumCulled = false; m.castShadow = m.receiveShadow = true; for (let i = 0; i < n; i++) m.setColorAt(i, _k.set(color)); s.scene.add(m); return { m, color(i, c) { m.setColorAt(i, _k.set(c)); m.instanceColor.needsUpdate = true; }, hide(i) { _m.makeScale(0, 0, 0); m.setMatrixAt(i, _m); }, done() { m.instanceMatrix.needsUpdate = true; } }; }
function rods(s, n, r, color, o) { const g = many(s, new THREE.CylinderGeometry(r, r, 1, 10), n, color, o); g.set = (i, a, b, k = 1) => { _d.subVectors(b, a); const l = _d.length(); if (l < 1e-4 || k < 0.02) return g.hide(i); _c.addVectors(a, b).multiplyScalar(0.5); _q.setFromUnitVectors(UP, _d.divideScalar(l)); _m.compose(_c, _q, _s.set(k, l, k)); g.m.setMatrixAt(i, _m); }; return g; }
function balls(s, n, r, color, w = 18, h = 13, o) { const g = many(s, new THREE.SphereGeometry(r, w, h), n, color, o); g.set = (i, p, k = 1) => { _m.makeScale(k, k, k); _m.setPosition(p); g.m.setMatrixAt(i, _m); }; return g; }

// 炭素18個の鎖を、結合の長さ（Å）と角度から組み立てる。kind 0＝飽和、1＝シス、2＝トランス。二重結合は9番目と10番目の炭素のあいだ
function build(kind) {
  const C = [V()], db = kind > 0; let h = 34 * RAD, sg = -1;
  for (let i = 1; i < 18; i++) { const L = db && i === 9 ? 1.34 : 1.53; const p = C[i - 1]; C.push(V(p.x + L * Math.cos(h), p.y + L * Math.sin(h))); const j = i + 1, sp2 = db && (j === 9 || j === 10); h += sg * (sp2 ? 53 : 68) * RAD; if (!(kind === 1 && j === 9)) sg = -sg; }   // シスでは、二重結合の両どなりが同じ側へ曲がる
  const a = Math.atan2(C[17].y - C[0].y, C[17].x - C[0].x), rot = p => { const x = p.x, y = p.y; p.x = x * Math.cos(-a) - y * Math.sin(-a); p.y = x * Math.sin(-a) + y * Math.cos(-a); }; C.forEach(rot);
  const up = (C[8].y + C[9].y) / 2 < (C[0].y + C[17].y) / 2 - 1; if (up) C.forEach(p => { p.y = -p.y; });
  const cx = (C[0].x + C[17].x) / 2, cy = (Math.max(...C.map(p => p.y)) + Math.min(...C.map(p => p.y))) / 2; C.forEach(p => { p.x -= cx; p.y -= cy; });
  const H = [], Z = V(0, 0, 1), u1 = V(), u2 = V(), bis = [];
  for (let j = 1; j < 17; j++) { u1.subVectors(C[j - 1], C[j]).normalize(); u2.subVectors(C[j + 1], C[j]).normalize(); const b = u1.clone().add(u2).normalize().negate(); bis[j] = b; const sp2 = db && (j === 8 || j === 9), c = sp2 ? 1.08 : 1.09 * Math.cos(54.5 * RAD), z = sp2 ? 0 : 1.09 * Math.sin(54.5 * RAD); H.push([C[j].clone().addScaledVector(b, c).addScaledVector(Z, z), 1], [C[j].clone().addScaledVector(b, c).addScaledVector(Z, -z), sp2 ? 0 : 1]); }
  u1.subVectors(C[17], C[16]).normalize(); const p1 = bis[16].clone().addScaledVector(u1, -bis[16].dot(u1)).normalize(); for (const q of [0, 120, 240]) H.push([C[17].clone().addScaledVector(u1, 0.36).addScaledVector(p1, 1.03 * Math.cos(q * RAD)).addScaledVector(Z, 1.03 * Math.sin(q * RAD)), 1]);
  u1.subVectors(C[0], C[1]).normalize(); const rt = (v, d) => V(v.x * Math.cos(d) - v.y * Math.sin(d), v.x * Math.sin(d) + v.y * Math.cos(d)); const o1 = rt(u1, 60 * RAD), o2 = rt(u1, -60 * RAD), O = [C[0].clone().addScaledVector(o1, 1.21), C[0].clone().addScaledVector(o2, 1.34)]; H.push([O[1].clone().addScaledVector(o1, 0.97), 1]);
  return { C, H, O };
}
const MOL = [0, 1, 2].map(build);

// ---- 1枚目：1分子の形 ----
figure('fig3d-1', {
  bg: 0xeef1f7, fov: 28, size: 7, hemi: 1.6, sunI: 2.4, swing: 0.22, phMin: -0.1,
  cam: { tgt: [0, 0.1, 0], dist: 11.5, th: -0.25, ph: 0.12 }, auto: 6.5,
  steps: [
    { b: 'ステアリン酸', note: '飽和脂肪酸。炭素どうしの結合がすべて単結合で、鎖はまっすぐのびます。', cam: { tgt: [-0.25, 0.1, 0], dist: 14, th: -0.24, ph: 0.14 } },
    { b: 'オレイン酸', note: 'シス型の不飽和脂肪酸。二重結合の2つのHが同じ側にあり、鎖はそこで折れ曲がります。', cam: { tgt: [-0.1, 0.1, 0], dist: 13.6, th: -0.12, ph: 0.08 } },
    { b: 'エライジン酸', note: 'トランス型の不飽和脂肪酸。2つのHが反対側にあり、二重結合があっても鎖はほぼまっすぐです。', cam: { tgt: [-0.25, 0.1, 0], dist: 14, th: 0.2, ph: 0.12 } },
  ],
  build(s) {
    const K = 0.42, G = MOL.map(m => ({ C: m.C.map(p => p.clone().multiplyScalar(K)), H: m.H.map(q => [q[0].clone().multiplyScalar(K), q[1]]), O: m.O.map(p => p.clone().multiplyScalar(K)) }));
    const nH = G[0].H.length, cur = { C: G[0].C.map(p => p.clone()), H: G[0].H.map(q => [q[0].clone(), q[1]]), O: G[0].O.map(p => p.clone()) };
    const bC = balls(s, 18, 0.19, 0x465063), bH = balls(s, nH, 0.125, 0xf6f8fb), bO = balls(s, 2, 0.2, 0xe2473c), rC = rods(s, 18, 0.065, 0x7c8798), rH = rods(s, nH, 0.04, 0xc9d2dc), rO = rods(s, 3, 0.05, 0x7c8798);
    // 鎖全体のりんかく（うすい筒）
    const hull = G.map(g => { const P = []; for (let i = 0; i < 17; i++) P.push(g.C[i].clone().add(g.C[i + 1]).multiplyScalar(0.5)); const m = new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(P), 60, 0.62, 18), mat(0x7fb2e6, { transparent: true, opacity: 0, depthWrite: false })); m.renderOrder = 4; s.scene.add(m); return m; }); hull[1].material.color.set(0xf5a548); hull[2].material.color.set(0x86c49a);
    const La = s.label('カルボキシ基', [0, 0, 0]), Lb = s.label('C=C 二重結合', [0, 0, 0], { acc: true }), Lc = s.label('H', [0, 0, 0], { dk: true }), Ld = s.label('H', [0, 0, 0], { dk: true }), Le = s.label('まっすぐ', [0, 0, 0]);
    let dbl = 0; const a = V(), b = V(), n = V();
    return (t, dt) => {
      const g = G[s.step], k = Math.min(1, dt * 5); cur.C.forEach((p, i) => p.lerp(g.C[i], k)); cur.O.forEach((p, i) => p.lerp(g.O[i], k)); cur.H.forEach((q, i) => { q[0].lerp(g.H[i][0], k); q[1] += (g.H[i][1] - q[1]) * k; }); dbl += ((s.step ? 1 : 0) - dbl) * k;
      cur.C.forEach((p, i) => { bC.set(i, p); const on = dbl > 0.5 && (i === 8 || i === 9); bC.color(i, on ? 0xf08a24 : 0x465063); if (i < 17) { if (i === 8) { n.subVectors(cur.C[9], p); a.set(-n.y, n.x, 0).normalize().multiplyScalar(0.075 * dbl); rC.set(8, b.addVectors(p, a), n.addVectors(cur.C[9], a)); rC.color(8, on ? 0xf08a24 : 0x7c8798); rC.color(17, 0xf08a24); a.negate(); if (dbl > 0.1) rC.set(17, b.addVectors(p, a), n.addVectors(cur.C[9], a)); else rC.hide(17); } else rC.set(i, p, cur.C[i + 1]); } });
      cur.H.forEach((q, i) => { bH.set(i, q[0], Math.max(0.001, q[1])); const j = i < 32 ? cur.C[1 + (i >> 1)] : i < 35 ? cur.C[17] : cur.O[1]; rH.set(i, j, q[0], q[1]); const hot = dbl > 0.5 && (i === 14 || i === 16); bH.color(i, hot ? 0xff7fa6 : 0xf6f8fb); });
      cur.O.forEach((p, i) => bO.set(i, p)); a.subVectors(cur.O[0], cur.C[0]); n.set(-a.y, a.x, 0).normalize().multiplyScalar(0.06); rO.set(0, a.addVectors(cur.C[0], n), b.addVectors(cur.O[0], n)); n.negate(); rO.set(1, a.addVectors(cur.C[0], n), b.addVectors(cur.O[0], n)); rO.set(2, cur.C[0], cur.O[1]);
      for (const g2 of [bC, bH, bO, rC, rH, rO]) g2.done(); hull.forEach((m, i) => { m.material.opacity += ((i === s.step ? 0.2 : 0) - m.material.opacity) * k; m.visible = m.material.opacity > 0.01; });
      La.at(cur.C[0].x + 0.3, cur.C[0].y - 1.35, 0); Lb.show = Lc.show = Ld.show = s.step > 0; a.addVectors(cur.C[8], cur.C[9]).multiplyScalar(0.5); Lb.at(s.step === 1 ? a.x : a.x + 2.7, a.y - 1.35, 0); Lc.at(cur.H[14][0].x - 0.12, cur.H[14][0].y + (cur.H[14][0].y > a.y ? 0.08 : -0.52), 0); Ld.at(cur.H[16][0].x + 0.12, cur.H[16][0].y + (cur.H[16][0].y > a.y ? 0.08 : -0.52), 0);
      Le.set(['まっすぐ', '折れ曲がる', 'ほぼまっすぐ'][s.step]); Le.at(cur.C[14].x, cur.C[14].y + 0.95, 0);
    };
  },
});

// ---- 2枚目：並び方と融けるようす ----
figure('fig3d-2', {
  bg: 0xf3eee4, fov: 28, size: 6.5, hemi: 1.45, sunI: 2.5, swing: 0.16, phMin: 0,
  cam: { tgt: [0, 2.1, 0], dist: 14.5, th: 0.2, ph: 0.2 }, auto: 7.5,
  steps: [
    { b: '0℃', note: '両方とも固体。まっすぐなステアリン酸はすき間なく、折れ曲がったオレイン酸はすき間をあけて並びます。', cam: { tgt: [0.1, 2.1, 0], dist: 15.4, th: 0.06, ph: 0.16 } },
    { b: '引き合い', note: '緑の光は、となりの分子と近くで引き合っている所。ステアリン酸は鎖の全体で、オレイン酸は少しの所でしか引き合えません。', cam: { tgt: [0.1, 2.15, 0], dist: 15, th: -0.08, ph: 0.12 } },
    { b: '30℃', note: '引き合う力の弱いオレイン酸（融点 約13℃）は、並びがくずれて液体に。ステアリン酸は固体のままです。', cam: { tgt: [0.1, 1.95, 0], dist: 15.4, th: 0.12, ph: 0.2 } },
    { b: '80℃', note: 'ステアリン酸（融点 約70℃）も液体に。くずれたのは並び方だけで、分子の中の鎖は切れていません。', cam: { tgt: [0.1, 1.8, 0], dist: 15.4, th: 0.04, ph: 0.24 } },
  ],
  build(s) {
    ground(s, { r: 6.4, color: 0xfbf8f1, edge: 0xd9cfbd });
    const NM = 12, NP = 18, K = 0.195, R = 0.37, up = s.scene, side = [];
    // 鎖のまん中の線（ジグザグをならしたもの）を立てて使う。上がカルボキシ基
    const mid = kind => { const C = MOL[kind].C, P = []; for (let i = 0; i < NP; i++) { const a = C[Math.max(0, i - 1)], b = C[i], c = C[Math.min(17, i + 1)]; P.push(V((a.y + 2 * b.y + c.y) / 4 * K, -(a.x + 2 * b.x + c.x) / 4 * K, 0)); } return P; };
    for (const [kind, cx, gap, col] of [[0, -2.55, 0.78, 0x5a8fd0], [1, 2.75, 1.2, 0xf0a13c]]) {
      const P0 = mid(kind), mol = [], glow = [];
      for (let m = 0; m < NM; m++) {
        const r = Math.floor(m / 4), c = m % 4, x = (c - 1.5 + (r % 2) * 0.5 - 0.25) * gap, z = (r - 1) * gap * 0.87, yaw = kind ? (rnd() - 0.5) * 1.5 : 0; const yw = new THREE.Quaternion().setFromAxisAngle(UP, yaw);
        const ang = rnd() * 6.28, rr = 1.55 * Math.sqrt(rnd()), pos = V(rr * Math.cos(ang), 0.55 + (m % 6) * 0.42, rr * Math.sin(ang) * 0.9); const q1 = new THREE.Quaternion().setFromEuler(new THREE.Euler(rnd() * 6, rnd() * 6, rnd() * 6));
        // 液体のときの形：鎖がゆるやかにくねる
        const P1 = []; { const p = V(), d = V(0, -1, 0), ax = V(rnd() - 0.5, rnd() - 0.5, rnd() - 0.5).normalize(); for (let i = 0; i < NP; i++) { P1.push(p.clone()); d.applyAxisAngle(ax, 0.16 + 0.1 * Math.sin(i * 0.8 + m)).normalize(); if (i % 5 === 4) ax.set(rnd() - 0.5, rnd() - 0.5, rnd() - 0.5).normalize(); if (kind && i === 8) d.applyAxisAngle(V(1, 0, 0.3).normalize(), 0.65); p.addScaledVector(d, 1.27 * K); } const g = V(); P1.forEach(q => g.add(q)); g.divideScalar(NP); P1.forEach(q => q.sub(g)); }
        mol.push({ x, z, yw, pos, q1, P1, ph: rnd() * 6, S: P0.map(p => p.clone().applyQuaternion(yw).add(V(x, 2.2, z))) });
      }
      const B = balls(s, NM * NP, R, col, 13, 9); mol.forEach((m, j) => { for (let i = 0; i < NP; i++) { const f = 0.92 + 0.12 * ((j * 7) % 5) / 4; _k.set(i < 1 ? 0xe2473c : col).multiplyScalar(i < 1 ? 1 : f); B.m.setColorAt(j * NP + i, _k); } });
      // 引き合っている所（となりの鎖との距離が近い所）
      for (let a = 0; a < NM; a++) for (let b = a + 1; b < NM; b++) { if (Math.hypot(mol[a].x - mol[b].x, mol[a].z - mol[b].z) > gap * 1.1) continue; for (let i = 1; i < NP; i += 2) { let best = 9, bj = 0; for (let j = 0; j < NP; j++) { const d = mol[a].S[i].distanceTo(mol[b].S[j]); if (d < best) { best = d; bj = j; } } if (best < 1.0) glow.push(mol[a].S[i].clone().add(mol[b].S[bj]).multiplyScalar(0.5)); } }
      const Gm = new THREE.InstancedMesh(new THREE.SphereGeometry(0.1, 9, 7), new THREE.MeshBasicMaterial({ color: 0x18b45c }), Math.max(1, glow.length)); Gm.frustumCulled = false; s.scene.add(Gm); side.push({ kind, cx, mol, B, glow, Gm, m: 0, op: 1, g: 0 });
    }
    s.label('ステアリン酸', [-2.55, 4.55, 0], { acc: true }); s.label('オレイン酸', [2.75, 4.55, 0], { acc: true }); const L1 = s.label('固体', [-2.55, 0, 2.6]), L2 = s.label('固体', [2.75, 0, 2.6]);
    const p = V(), q = new THREE.Quaternion(), c = V(), I = new THREE.Quaternion(), M = new THREE.Matrix4();
    return (t, dt) => {
      const T = [0, 0, 30, 80][s.step], hot = s.step === 1; L1.set(T > 70 ? '液体' : '固体'); L2.set(T > 13 ? '液体' : '固体');
      for (const o of side) {
        const melt = T > (o.kind ? 13.4 : 69.6) ? 1 : 0; o.m += (melt - o.m) * Math.min(1, dt * 1.6); o.op += ((hot ? 0.16 : 1) - o.op) * Math.min(1, dt * 5); o.g += ((hot ? 1 : 0) - o.g) * Math.min(1, dt * 4);
        const mt = o.B.m.material; const tr = o.op < 0.97; if (mt.transparent !== tr) { mt.transparent = tr; mt.depthWrite = !tr; mt.needsUpdate = true; o.B.m.castShadow = !tr; } mt.opacity = o.op;
        const vib = 0.012 + 0.0009 * T, sp = 0.35 + T * 0.008;
        o.mol.forEach((m, j) => {
          const k = sm(0, 1, clamp(o.m * 1.5 - (j % 4) * 0.12)); q.copy(I).slerp(m.q1, k); c.set(m.pos.x + 0.35 * Math.sin(t * sp + m.ph), m.pos.y + 0.18 * Math.sin(t * sp * 1.3 + m.ph * 2), m.pos.z + 0.35 * Math.cos(t * sp * 0.9 + m.ph)); if (k > 0) { _q.setFromAxisAngle(_d.set(Math.sin(m.ph), Math.cos(m.ph), 0.4).normalize(), k * 0.7 * Math.sin(t * sp * 0.8 + m.ph)); q.premultiply(_q); }
          for (let i = 0; i < NP; i++) { p.copy(m.P1[i]); const w = 0.12 * k * Math.sin(t * 2 * sp + i * 0.6 + m.ph); p.x += w; p.applyQuaternion(q).add(c); _c.copy(m.S[i]); _c.x += vib * Math.sin(t * 9 + i * 0.7 + m.ph); _c.z += vib * Math.cos(t * 8 + i * 0.6 + m.ph); p.lerpVectors(_c, p, k); p.y = Math.max(R, p.y); p.x += o.cx; o.B.set(j * NP + i, p, i ? 1 : 1.12); }
        }); o.B.done();
        o.Gm.visible = o.g > 0.02; o.glow.forEach((g, i) => { const z = o.g * (0.85 + 0.35 * Math.sin(t * 4 + i)); M.makeScale(z, z, z); M.setPosition(g.x + o.cx, g.y, g.z); o.Gm.setMatrixAt(i, M); }); o.Gm.instanceMatrix.needsUpdate = true;
      }
    };
  },
});
