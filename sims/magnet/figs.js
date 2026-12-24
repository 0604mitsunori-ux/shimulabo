// 磁力線：解説の3D図解。1枚目＝磁力線は磁石のまわりをぐるりと包み、中はS→N（丸い棒磁石の磁場を計算して線をたどっている）／2枚目＝切っても、どのかけらにもN極とS極
import { THREE, figure, mat, add } from '../../assets/three/fig3d.js';
import { sprite } from '../../assets/three/anim3d.js';
const PI = Math.PI, clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), lerp = (a, b, k) => a + (b - a) * k, sm = (a, b, x) => { x = clamp((x - a) / (b - a)); return x * x * (3 - 2 * x); };
const rnd = (seed => () => (seed = (seed * 16807) % 2147483647) / 2147483647)(711), RED = 0xd8402f, BLUE = 0x2f6fd0;
// ---- 磁力線の計算：長さ2LH・半径Rの丸い棒磁石（両はしの面に磁極があるとして足し合わせ、磁石の中では磁化を足す） ----
const LH = 1.15, R = 0.32, DISK = []; for (let i = 0; i < 7; i++) { const n = 6 + i * 6, a = R * R * ((i + 1) ** 2 - i * i) / 49 / n / 4; for (let j = 0; j < n; j++) DISK.push([R * (i + 0.5) / 7 * Math.cos(2 * PI * j / n), (R * (i + 0.5) / 7 * Math.sin(2 * PI * j / n)) ** 2, a]); }
const field = (x, y, o) => { let bx = 0, by = 0; for (const [q, w2, a] of DISK) for (let s = -1; s < 2; s += 2) { const dx = x - s * LH, dy = y - q, r2 = dx * dx + dy * dy + w2 + 1.6e-3, k = s * a / (r2 * Math.sqrt(r2)); bx += k * dx; by += k * dy; } if (Math.abs(x) < LH && Math.abs(y) < R) bx += 1; o[0] = bx; o[1] = by; return o; };
const trace = f => { let x = 0, y = R * f; const P = [[x, y]], o = [0, 0], h = 0.028; for (let i = 0; i < 700; i++) { field(x, y, o); let m = Math.hypot(...o); field(x + o[0] / m * h / 2, y + o[1] / m * h / 2, o); m = Math.hypot(...o); x += o[0] / m * h; y += o[1] / m * h; P.push([x, y]); if ((i > 6 && x <= 0) || Math.hypot(x, y) > 3.3) break; } return P; };
figure('fig3d-1', {
  bg: 0x111c36, size: 6, fov: 32, hemi: 1.6, sunI: 2.0, swing: 0.16, shadows: false, phMin: -0.3,
  cam: { tgt: [0, 0, 0], dist: 9.4, th: 0.1, ph: 1.0 }, auto: 7,
  steps: [
    { b: '紙の上', note: '磁石を平らな面で見たところです。砂鉄の実験で見えるのは、この面の線です。線はN極から出て、S極に入ります。', cam: { tgt: [0, 0, 0], dist: 9.4, th: 0.1, ph: 1.0 } },
    { b: 'ぐるりと', note: 'ほんとうは、上にも下にも、手前にも奥にも同じように広がっています。磁力線は、磁石をぐるりと包んでいます。', cam: { tgt: [0, 0, 0], dist: 9.4, th: 0.62, ph: 0.42 } },
    { b: '磁石の中', note: '磁石をすかして見ると、中ではS極からN極へ向かっています。磁力線は、外と中がつながった、切れ目のない輪です。', cam: { tgt: [0, 0, 0], dist: 8.3, th: 0.2, ph: 0.16 } },
  ],
  build(s) {
    const S = s.scene, G = new THREE.Group(); S.add(G); s.sun.castShadow = false;
    // 磁石（右がN極＝赤、左がS極＝青）
    const cap = (c, x) => { const m = new THREE.Mesh(new THREE.CylinderGeometry(R, R, LH, 48).rotateZ(PI / 2), mat(c, { roughness: 0.35, transparent: true })); m.position.x = x; m.renderOrder = 6; S.add(m); return m; }, mags = [cap(RED, LH / 2), cap(BLUE, -LH / 2)], ns = [['N', 0.72], ['S', -0.72]].map(([c, x]) => { const q = sprite(c, { color: '#ffffff', size: 0.62 }); q.position.set(x, 0, 0); q.material.depthTest = false; q.renderOrder = 9; S.add(q); return q; });
    // 紙
    const paper = new THREE.Mesh(new THREE.PlaneGeometry(7.4, 4.9).rotateX(-PI / 2), mat(0xf4f1e6, { transparent: true, opacity: 0.16, side: THREE.DoubleSide, depthWrite: false })); paper.position.y = -0.02; S.add(paper);
    // 線：1つの面の片側ぶん × 12方向
    const NP = 12, half = [0.3, 0.52, 0.66, 0.79, 0.89, 0.955].map(trace), cR = new THREE.Color(0xff8a70), cW = new THREE.Color(0xffe9a8), cB = new THREE.Color(0x7fb4ff), cc = new THREE.Color(), lines = [], lm = new THREE.MeshBasicMaterial({ vertexColors: true, toneMapped: false }), M = new THREE.Matrix4(), E = new THREE.Euler();
    for (const h of half) { const e = h[h.length - 1], closed = Math.abs(e[0]) < 0.05 && e[1] > R; const runs = closed ? [h.concat(h.slice(0, -1).reverse().map(p => [-p[0], p[1]]))] : [h, h.slice().reverse().map(p => [-p[0], p[1]])]; for (const r of runs) { const pt = r.filter((_, i) => i % 5 === 0 || i === r.length - 1).map(p => new THREE.Vector3(p[0], p[1], 0)), cv = new THREE.CatmullRomCurve3(pt), g = new THREE.TubeGeometry(cv, 90, 0.0155, 6), a = g.attributes.position, col = new Float32Array(a.count * 3); for (let i = 0; i < a.count; i++) { const x = a.getX(i), y = a.getY(i), ins = Math.abs(x) < LH && Math.abs(y) < R; if (ins) cc.setHex(0xffd23f); else { const k = clamp(0.5 + x / 2.6); k > 0.5 ? cc.copy(cW).lerp(cR, (k - 0.5) * 2) : cc.copy(cB).lerp(cW, k * 2); } col.set([cc.r, cc.g, cc.b], i * 3); } g.setAttribute('color', new THREE.BufferAttribute(col, 3)); const m = new THREE.InstancedMesh(g, lm, NP); m.frustumCulled = false; m.renderOrder = 2; G.add(m); const n = closed ? Math.max(2, Math.round(cv.getLength() / 1.5)) : 3, tb = Array.from({ length: 121 }, (_, i) => cv.getPointAt(i / 120)); lines.push({ m, tb, n, len: cv.getLength() }); } }
    const total = lines.reduce((a, l) => a + l.n, 0) * NP, cone = new THREE.InstancedMesh(new THREE.ConeGeometry(0.062, 0.2, 10), new THREE.MeshBasicMaterial({ color: 0xffffff, toneMapped: false }), total); cone.frustumCulled = false; cone.renderOrder = 7; S.add(cone);
    const ang = Array.from({ length: NP }, (_, i) => PI / 2 + i * 2 * PI / NP), pos = ang.map((a, i) => (i < NP / 2 ? PI / 2 : PI * 1.5)), sc = ang.map(() => 1), q1 = new THREE.Quaternion(), q2 = new THREE.Quaternion(), X = new THREE.Vector3(1, 0, 0), Z = new THREE.Vector3(0, 0, 1), p = new THREE.Vector3(), v = new THREE.Vector3(), one = new THREE.Vector3();
    const L0 = s.label('N極から出る', [2.7, 0.25, 0.35], { acc: true }), L1 = s.label('S極に入る', [-2.7, 0.25, 0.35]), L2 = s.label('中はS極→N極', [0, -1.12, 0.3], { acc: true }), L3 = s.label('外はN極→S極', [0, 1.5, 0.2]); let tr = 0, sp = 0; const tag = [['N', '#d8402f', 1.02], ['S', '#2f6fd0', -1.02]].map(([c, b, x]) => { const q = sprite(c, { color: '#ffffff', bg: b, size: 0.36 }); q.position.set(x, 0.56, 0); q.material.depthTest = false; q.renderOrder = 10; S.add(q); return q; });
    const flat = ang.map((a, i) => (i % 2 ? PI / 2 : PI * 1.5));
    return (t, dt) => {
      const k = s.step; tr += ((k === 2 ? 1 : 0) - tr) * Math.min(1, dt * 3); mags.forEach(m => { m.material.opacity = 1 - 0.7 * tr; m.material.depthWrite = tr < 0.4; }); sp += ((k ? 1 : 0) - sp) * Math.min(1, dt * 2.6); ns.forEach(q => { q.visible = tr < 0.4; }); tag.forEach(q => { q.visible = tr > 0.6; }); paper.material.opacity += ((k === 0 ? 0.16 : 0) - paper.material.opacity) * Math.min(1, dt * 4);
      for (let i = 0; i < NP; i++) { const g = k === 0 ? flat[i] : ang[i]; let d = g - pos[i]; pos[i] += d * Math.min(1, dt * 2.6); const want = k === 2 ? (i === 3 || i === 9 ? 1 : 0) : 1; sc[i] += (want - sc[i]) * Math.min(1, dt * 5); }
      let n = 0; for (const l of lines) { for (let i = 0; i < NP; i++) { E.set(pos[i], 0, 0); M.makeRotationFromEuler(E); if (sc[i] < 0.03) M.makeScale(0, 0, 0); else M.scale(one.setScalar(1)); l.m.setMatrixAt(i, M);
        q1.setFromAxisAngle(X, pos[i]); for (let j = 0; j < l.n; j++) { const u = ((j + 0.5) / l.n + t * 0.42 / l.len + i * 0.037) % 1, f = u * 120, a = Math.min(119, f | 0), A = l.tb[a], B = l.tb[a + 1]; p.lerpVectors(A, B, f - a); v.subVectors(B, A); q2.setFromAxisAngle(Z, Math.atan2(v.y, v.x) - PI / 2); q2.premultiply(q1); p.applyQuaternion(q1); const z = sc[i] * (i < 2 ? 1 : sp) * Math.min(1, Math.min(u, 1 - u) * 16); M.compose(p, q2, one.setScalar(Math.max(0.0001, z))); cone.setMatrixAt(n++, M); } } l.m.instanceMatrix.needsUpdate = true; } cone.instanceMatrix.needsUpdate = true;
      L0.show = L1.show = k < 2; L2.show = L3.show = k === 2;
    };
  },
});

// ---- 2枚目：磁石を切る。中の小さな磁石は模式的に36×3こ ----
figure('fig3d-2', {
  bg: 0xf1ede4, size: 5, fov: 30, hemi: 1.7, sunI: 2.0, swing: 0.09, phMin: 0,
  cam: { tgt: [0, 0.55, 0], dist: 9.7, th: 0.16, ph: 0.34 }, auto: 7,
  steps: [
    { b: 'ただの鉄', note: '鉄の中は、小さな磁石がたくさん集まったようになっています。向きがばらばらだと、おたがいに打ち消し合って、磁石のはたらきは出ません。' },
    { b: '磁石', note: '小さな磁石の向きがそろうと、全体が1本の磁石になります。片方のはしがN極、反対のはしがS極です。' },
    { b: '切る', note: 'まん中で切ると、切り口に新しいN極とS極があらわれます。中の小さな磁石は、同じ向きにならんだままだからです。' },
    { b: 'また切る', note: 'もう一度切っても同じです。どんなに小さくしても、N極だけ・S極だけの磁石にはなりません。' },
  ],
  build(s) {
    const S = s.scene, NX = 12, CW = 0.42, BH = 1.26, Y = 0.76, W = NX * CW; const tb = add(s, new THREE.BoxGeometry(8.4, 0.16, 3.2), 0xd8c4a0, [0, -0.1, 0]); tb.castShadow = false;
    const bodies = [0, 1, 2, 3].map(i => { const g = new THREE.Group(); S.add(g); const w = W / 4, m = mat(0xaeb9c1, { transparent: true, opacity: 0.3, roughness: 0.15, depthWrite: false }), b = add(s, new THREE.BoxGeometry(w, BH, BH), m, [0, Y, 0], g); b.renderOrder = 5; b.receiveShadow = false; const fr = new THREE.LineSegments(new THREE.EdgesGeometry(new THREE.BoxGeometry(w, BH, BH)), new THREE.LineBasicMaterial({ color: 0x6d7b85, transparent: true, opacity: 0.45 })); fr.position.y = Y; g.add(fr); const cp = [-1, 1].map(d => { const c = add(s, new THREE.BoxGeometry(0.09, BH + 0.03, BH + 0.03), mat(d < 0 ? BLUE : RED, { roughness: 0.4, transparent: true, opacity: 0.92 }), [d * (w / 2 - 0.03), Y, 0], g), q = sprite(d < 0 ? 'S' : 'N', { color: '#ffffff', bg: d < 0 ? '#2f6fd0' : '#d8402f', size: 0.5 }); q.position.set(d * (w / 2 - 0.26), Y + BH / 2 + 0.34, 0); q.material.depthTest = false; q.renderOrder = 9; g.add(q); return { c, q, k: 0 }; }); return { g, cp, x: 0, m }; });
    const N = NX * 3 * 3, hg = new THREE.BoxGeometry(0.17, 0.19, 0.2), mr = new THREE.InstancedMesh(hg, mat(RED, { roughness: 0.45 }), N), mb = new THREE.InstancedMesh(hg, mat(BLUE, { roughness: 0.45 }), N); mr.frustumCulled = mb.frustumCulled = false; S.add(mr, mb); const D = Array.from({ length: N }, (_, i) => { const q = new THREE.Quaternion().setFromEuler(new THREE.Euler(rnd() * 6.28, rnd() * 6.28, rnd() * 6.28)); return { ix: i % NX, y: ((i / NX | 0) % 3 - 1) * 0.38, z: ((i / NX / 3 | 0) - 1) * 0.38, q, w: rnd() }; }), I = new THREE.Quaternion(), Q = new THREE.Quaternion(), M = new THREE.Matrix4(), p = new THREE.Vector3(), o = new THREE.Vector3(), one = new THREE.Vector3(1, 1, 1);
    const L0 = s.label('向きがばらばら', [0, 1.75, 0]), L1 = s.label('向きがそろう', [0, 1.75, 0], { acc: true }), L2 = s.label('新しいN極とS極', [0, -0.45, 1.3], { acc: true }); let al = 0;
    return (t, dt) => {
      const k = s.step; al = clamp(al + (k > 0 ? 1 : -1) * dt * 0.6); const g2 = k === 2 ? 0.85 : k === 3 ? 0.72 : 0, g4 = k === 3 ? 0.46 : 0, tx = [-(g2 / 2 + g4), -g2 / 2, g2 / 2, g2 / 2 + g4]; bodies.forEach((b, i) => { b.x += (tx[i] - b.x) * Math.min(1, dt * (s.st > 0.4 ? 3 : 0)); b.g.position.x = (i - 1.5) * W / 4 + b.x; });
      const gap = i => bodies[i + 1].x - bodies[i].x; bodies.forEach((b, i) => b.cp.forEach((c, j) => { const open = j ? (i === 3 ? 1 : sm(0.06, 0.3, gap(i))) : (i === 0 ? 1 : sm(0.06, 0.3, gap(i - 1))), v = open * sm(0.55, 1, al); c.c.visible = c.q.visible = v > 0.02; c.c.material.opacity = 0.92 * v; const z = 0.5 * Math.max(0.01, v) * (1 + 0.06 * Math.sin(t * 3)); c.q.scale.set(z, z, 1); }));
      D.forEach((d, i) => { const e = sm(d.w * 0.5, d.w * 0.5 + 0.5, al); Q.copy(d.q).slerp(I, e); if (e > 0.99) Q.identity(); else if (e < 0.02) Q.copy(d.q); const x = (d.ix - (NX - 1) / 2) * CW + bodies[d.ix / 3 | 0].x; for (const [m, h] of [[mr, 0.085], [mb, -0.085]]) { o.set(h, 0, 0).applyQuaternion(Q); p.set(x + o.x, Y + d.y + o.y, d.z + o.z); M.compose(p, Q, one); m.setMatrixAt(i, M); } }); mr.instanceMatrix.needsUpdate = mb.instanceMatrix.needsUpdate = true;
      L0.show = k === 0; L1.show = k === 1; L2.show = k >= 2;
    };
  },
});
