// ニューロンの興奮：解説の3D図解。1枚目＝膜のナトリウム・カリウムチャネルが順に開く／2枚目＝髄鞘の巻きつきと跳躍伝導（電位の値はページの表と同じ）
import { THREE, figure, mat, add } from '../../assets/three/fig3d.js';
const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), UP = V(0, 1, 0), TAU = Math.PI * 2;
const lerp = (a, b, k) => a + (b - a) * k, clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), sm = (a, b, x) => { x = clamp((x - a) / (b - a)); return x * x * (3 - 2 * x); };
const rnd = (seed => () => (seed = (seed * 16807) % 2147483647) / 2147483647)(4021);
const _m = new THREE.Matrix4(), _q = new THREE.Quaternion(), _s = V(), _p = V();
const inst = (s, geo, m, n, parent) => { const o = new THREE.InstancedMesh(geo, m, n); o.frustumCulled = false; (parent || s.scene).add(o); o.put = (i, x, y, z, k = 1, q) => { _m.compose(_p.set(x, y, z), q || _q.identity(), _s.setScalar(Math.max(k, 0.0001))); o.setMatrixAt(i, _m); }; o.done = () => { o.instanceMatrix.needsUpdate = true; }; return o; };

// ---- 1枚目：膜のチャネル ----
figure('fig3d-1', {
  bg: 0x0f2236, fog: [12, 24], fov: 30, shadows: false, hemi: 1.6, sunI: 2.4, swing: 0.12, phMin: -0.2,
  cam: { tgt: [0, 0, 0], dist: 9.8, th: 0.2, ph: 0.2 }, auto: 7,
  steps: [
    { b: '①静止', note: '静止電位（約−70 mV）。電位依存性のチャネルはどちらも閉じています。外側は＋、内側は−です。', cam: { tgt: [0, 0, 0], dist: 10.2, th: 0.24, ph: 0.2 } },
    { b: '②脱分極', note: '紫のチャネルが開き、Na⁺が外から内へ流れこみます。内側が＋に変わり、約+35 mVまで上がります。', cam: { tgt: [-0.8, 0, 0], dist: 9.2, th: -0.1, ph: 0.12 } },
    { b: '③再分極', note: '紫のチャネルは内側からふさがれ（不活性化）、こんどはオレンジのチャネルが開いて、K⁺が内から外へ出ます。', cam: { tgt: [0.8, 0, 0], dist: 9.2, th: 0.24, ph: 0.12 } },
    { b: '④過分極', note: 'オレンジのチャネルはおくれて閉じるので、K⁺が出すぎて約−81 mVまで下がります。そのあと、静止電位にもどります。', cam: { tgt: [0.3, 0, 0], dist: 10.2, th: 0.16, ph: 0.2 } },
  ],
  build(s) {
    const NAX = -2.05, KX = 2.05, HOLE = 0.98, D = 0.36, cells = [];
    for (let x = -5.6; x <= 5.6; x += D) for (let z = -2.1; z <= 1.0; z += D) if (Math.hypot(x - NAX, z) > HOLE && Math.hypot(x - KX, z) > HOLE) cells.push([x + (rnd() - 0.5) * 0.08, z + (rnd() - 0.5) * 0.08, rnd() * 6]);
    const n = cells.length, head = inst(s, new THREE.SphereGeometry(0.185, 11, 8), mat(0x8fb7d9, { roughness: 0.4 }), n * 2), tail = inst(s, new THREE.CylinderGeometry(0.04, 0.03, 0.56, 5), mat(0xe9d9a6), n * 4);
    // チャネル：4つのたばが穴を囲む。手前の2つはすき通らせて中を見せる
    const chan = (x, col) => { const g = new THREE.Group(); g.position.x = x; s.scene.add(g); const L = []; for (let i = 0; i < 4; i++) { const a = Math.PI / 4 + i * Math.PI / 2, front = Math.sin(a) > 0; const p = new THREE.Group(); const m = new THREE.Mesh(new THREE.CapsuleGeometry(0.42, 1.35, 8, 20), mat(col, front ? { transparent: true, opacity: 0.34, depthWrite: false, roughness: 0.3 } : { roughness: 0.35 })); m.renderOrder = front ? 5 : 0; p.add(m); g.add(p); L.push({ p, a }); } g.set = k => L.forEach(o => { const r = lerp(0.43, 0.68, k); o.p.position.set(Math.cos(o.a) * r, 0, Math.sin(o.a) * r); o.p.rotation.set(-Math.sin(o.a) * 0.13 * (1 - k), 0, Math.cos(o.a) * 0.13 * (1 - k)); }); g.set(0); return g; };
    const cNa = chan(NAX, 0xa06be8), cK = chan(KX, 0xf0913a), plug = new THREE.Mesh(new THREE.SphereGeometry(0.33, 20, 14), mat(0x5e35a8, { roughness: 0.4 })); s.scene.add(plug);
    const rope = new THREE.Mesh(new THREE.CylinderGeometry(0.05, 0.05, 1, 8), mat(0x5e35a8)); s.scene.add(rope);
    const matNa = mat(0xc79bff, { roughness: 0.3, emissive: 0x4a1f8a, emissiveIntensity: 0.5 }), matK = mat(0xffb35c, { roughness: 0.35, emissive: 0x7a3a00, emissiveIntensity: 0.4 }), gNa = new THREE.SphereGeometry(0.15, 14, 10), gK = new THREE.BoxGeometry(0.25, 0.25, 0.25);
    const mk = (N, y0, y1) => Array.from({ length: N }, () => [(rnd() - 0.5) * 10.4, y0 + rnd() * (y1 - y0), (rnd() - 0.6) * 3.2, rnd() * 6.28]);
    const pNa = [...mk(40, 1.25, 2.9), ...mk(5, -2.6, -1.35)], pK = [...mk(40, -2.9, -1.35), ...mk(5, 1.35, 2.7)], iNa = inst(s, gNa, matNa, pNa.length), iK = inst(s, gK, matK, pK.length);
    const NF = 18, fNa = inst(s, gNa, matNa, NF), fK = inst(s, gK, matK, NF), off = Array.from({ length: NF }, (_, i) => [i / NF, (rnd() - 0.5) * 2.6, (rnd() - 0.5) * 1.6, rnd() * 6]);
    // ＋と−（膜の両側の電荷のかたより）
    const cr = new THREE.Shape(), w = 0.055, l = 0.17; cr.moveTo(-w, -l); for (const [x, y] of [[w, -l], [w, -w], [l, -w], [l, w], [w, w], [w, l], [-w, l], [-w, w], [-l, w], [-l, -w], [-w, -w]]) cr.lineTo(x, y);
    const gP = new THREE.ExtrudeGeometry(cr, { depth: 0.07, bevelEnabled: false }), gM = new THREE.BoxGeometry(0.34, 0.11, 0.07), XS = [-4.6, -3.7, -0.55, 0.2, 0.95, 3.6, 4.5], nX = XS.length;
    const plus = inst(s, gP, new THREE.MeshBasicMaterial({ color: 0xff7a6b }), nX * 2), minus = inst(s, gM, new THREE.MeshBasicMaterial({ color: 0x7fd0ff }), nX * 2);
    const LN = s.label('Na⁺チャネル', [NAX, 1.35, 0.4]), LK = s.label('K⁺チャネル', [KX, 1.35, 0.4]), LM = s.label('細胞内 約−70 mV', [0, -2, 0.5], { acc: true }), LO = s.label('細胞外', [-3.7, 2.35, 0]), LI = s.label('細胞内', [-3.7, -2.2, 0]), LF = s.label('', [0, 0, 0]), LB = s.label('ふさぐ', [NAX - 0.5, -1.55, 0.5]);
    let oN = 0, oK = 0, inv = 0, pl = 0, last = '';
    return (t, dt) => {
      const k = s.step, st = s.st, e = Math.min(1, dt * 5);
      const wN = k === 1 && st > 0.7 ? 1 : 0, wK = k === 2 && st > 0.9 ? 1 : k === 3 && st < 3.6 ? 0.75 : 0, wP = (k === 2 && st > 0.2) || k === 3 ? 1 : 0; oN += (wN - oN) * e; oK += (wK - oK) * e; pl += (wP - pl) * e;
      const mv = k === 0 ? -70 : k === 1 ? lerp(-70, 35, sm(0.9, 3.4, st)) : k === 2 ? lerp(35, -70, sm(1.2, 4.6, st)) : st < 3.4 ? lerp(-70, -81, sm(0.2, 2.6, st)) : lerp(-81, -70, sm(3.8, 5.8, st)); inv += ((mv > -10 ? 1 : 0) - inv) * Math.min(1, dt * 4);
      const tx = '細胞内 約' + (mv > 0.5 ? '+' : mv < -0.5 ? '−' : '') + Math.abs(Math.round(mv)) + ' mV'; if (tx !== last) { LM.set(tx); last = tx; }
      cells.forEach((c, i) => { const y = 0.03 * Math.sin(t * 1.6 + c[2]); head.put(i * 2, c[0], 0.76 + y, c[1]); head.put(i * 2 + 1, c[0], -0.76 + y, c[1]); for (const q of [0, 1]) { tail.put(i * 4 + q, c[0] + (q - 0.5) * 0.13, 0.36 + y, c[1]); tail.put(i * 4 + 2 + q, c[0] + (q - 0.5) * 0.13, -0.36 + y, c[1]); } }); head.done(); tail.done();
      cNa.set(oN); cK.set(oK); plug.position.set(NAX - 0.55 * (1 - pl), -1.75 + 0.72 * pl + 0.05 * Math.sin(t * 2) * (1 - pl), 0.15 * (1 - pl)); const a = _p.set(NAX - 0.62, -0.85, -0.1).clone(), d = plug.position.clone().sub(a); rope.position.copy(a).addScaledVector(d, 0.5); rope.scale.y = d.length(); rope.quaternion.setFromUnitVectors(UP, d.normalize());
      const drift = (P, I) => { P.forEach((p, i) => I.put(i, p[0] + 0.22 * Math.sin(t * 0.7 + p[3]), p[1] + 0.16 * Math.sin(t * 0.9 + p[3] * 2), p[2] + 0.2 * Math.cos(t * 0.6 + p[3]), 1, _q.setFromAxisAngle(UP, p[3] + t * 0.3))); I.done(); }; drift(pNa, iNa); drift(pK, iK);
      // 開いている間だけ、濃い方からうすい方へ穴を通る
      const run = (I, x, o, dir) => { I.visible = o > 0.15; if (!I.visible) return; off.forEach((q, i) => { const u = (q[0] + t * 0.42) % 1, y = lerp(2.5, -2.5, u) * dir, sp = sm(0.8, 2.4, Math.abs(y)); I.put(i, x + q[1] * sp, y, q[2] * sp, Math.min(1, Math.min(u, 1 - u) * 9) * sm(0.15, 0.7, o), _q.setFromAxisAngle(UP, q[3] + t)); }); I.done(); }; run(fNa, NAX, oN, 1); run(fK, KX, oK, -1);
      XS.forEach((x, i) => { const u = clamp(inv * 1.6 - Math.abs(x - NAX) * 0.09); for (const [j, y, pos] of [[0, 1.12, 1 - u], [1, -1.12, u]]) { plus.put(i * 2 + j, x, y, 1.15, sm(0.5, 1, pos)); minus.put(i * 2 + j, x, y, 1.18, sm(0.5, 1, 1 - pos)); } }); plus.done(); minus.done();
      LM.at(k === 1 ? 1.35 : 0, -2, 0.5); LF.show = oN > 0.5 || oK > 0.5; if (oN > 0.5) { LF.set('Na⁺が中へ ↓'); LF.at(NAX + 1.35, -1.75, 0.6); } else { LF.set('K⁺が外へ ↑'); LF.at(KX - 1.3, 1.95, 0.6); } LB.show = pl > 0.8 && k === 2; LO.show = LI.show = k === 0 || k === 3;
    };
  },
});

// ---- 2枚目：髄鞘と跳躍伝導 ----
figure('fig3d-2', {
  bg: 0x231a2c, fog: [16, 34], fov: 30, shadows: false, hemi: 1.6, sunI: 2.4, swing: 0.12, phMin: -0.1,
  cam: { tgt: [0.4, 0, 0], dist: 7, th: 0.95, ph: 0.2 }, auto: 8,
  steps: [
    { b: '巻きつく', note: '髄鞘は、シュワン細胞などの膜が軸索のまわりに何重にも巻きついたものです。電気を通しにくい、おおいになります。', cam: { tgt: [0.5, 0.05, 0], dist: 6.6, th: 1.0, ph: 0.2 }, sec: 8 },
    { b: '切れ目', note: 'おおいには、ところどころに切れ目があります。ここがランビエ絞輪で、軸索の膜がむき出しです。', cam: { tgt: [0, 0, 0], dist: 12.4, th: 0.3, ph: 0.2 }, sec: 6 },
    { b: 'とびとび', note: '切れ目が興奮すると、電流が軸索の中を次の切れ目まで流れ、そこを興奮させます。だから、すべての場所を順に興奮させるより速く伝わります。', cam: { tgt: [0, 0, 0], dist: 12.6, th: 0.08, ph: 0.16 }, sec: 12 },
  ],
  build(s) {
    const AX = 0.44, NODE = [-4.5, -1.5, 1.5, 4.5], LEN = 2.5, TURN = 6, PIT = 0.075, TH = 0.055, S = 260;
    const axon = new THREE.Mesh(new THREE.CylinderGeometry(AX, AX, 19, 40, 1, true), mat(0xf3b9a0, { roughness: 0.45, transparent: true, opacity: 1 })); axon.rotation.z = Math.PI / 2; s.scene.add(axon);
    const capA = new THREE.Mesh(new THREE.CircleGeometry(AX, 40), mat(0xf8d2bf)); capA.rotation.y = Math.PI / 2; s.scene.add(capA);
    // うず巻きの膜（巻く角度の順に面を並べ、描く量を増やすと巻きついていく）
    const P = [], I = []; for (let i = 0; i <= S; i++) { const th = i / S * TURN * TAU, r = AX + 0.03 + PIT * th / TAU; for (const [q, x] of [[0, -0.5], [TH, -0.5], [TH, 0.5], [0, 0.5]]) P.push(x * LEN, (r + q) * Math.cos(th), (r + q) * Math.sin(th)); if (i < S) for (const [a, b] of [[0, 1], [1, 2], [2, 3], [3, 0]]) { const m = i * 4, k = m + 4; I.push(m + a, m + b, k + a, k + a, m + b, k + b); } }
    const g0 = new THREE.BufferGeometry(); g0.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g0.setIndex(I); const geo = g0.toNonIndexed(); geo.computeVertexNormals(); const VN = geo.attributes.position.count;
    const mm = mat(0xf2e6b8, { side: THREE.DoubleSide, roughness: 0.55, transparent: true, opacity: 1 }), cx = [-6, -3, 0, 3, 6], sheath = cx.map(x => { const m = new THREE.Mesh(geo, mm); m.position.x = x; s.scene.add(m); return m; });
    const gGrow = geo.clone(); sheath[2].geometry = gGrow; const RO = AX + 0.03 + PIT * TURN + TH;
    const sch = cx.map((x, i) => { const m = new THREE.Mesh(new THREE.SphereGeometry(1, 26, 18), mat(0xe9a7b8, { roughness: 0.5, transparent: true, opacity: 1 })); m.scale.set(0.62, 0.24, 0.34); m.position.set(x, RO + 0.05, 0); s.scene.add(m); const nu = new THREE.Mesh(new THREE.SphereGeometry(1, 18, 12), mat(0x9a5bb0, { transparent: true, opacity: 1 })); nu.scale.set(0.42, 0.6, 0.6); nu.position.y = 0.45; m.add(nu); return m; });
    const glow = NODE.map(x => { const m = new THREE.Mesh(new THREE.CylinderGeometry(AX + 0.02, AX + 0.02, 0.5, 36, 1, true), new THREE.MeshBasicMaterial({ color: 0xff5a3c, transparent: true, opacity: 0, side: THREE.DoubleSide })); m.rotation.z = Math.PI / 2; m.position.x = x; s.scene.add(m); return m; });
    const halo = NODE.map(x => { const m = new THREE.Mesh(new THREE.TorusGeometry(0.75, 0.05, 10, 44), new THREE.MeshBasicMaterial({ color: 0xff8a3c, transparent: true, opacity: 0 })); m.rotation.y = Math.PI / 2; m.position.x = x; s.scene.add(m); return m; });
    const NC = 26, cur = inst(s, new THREE.SphereGeometry(0.1, 12, 9), new THREE.MeshBasicMaterial({ color: 0xff8a00, transparent: true, depthTest: false }), NC), NI = 10, na = inst(s, new THREE.SphereGeometry(0.1, 12, 9), mat(0x9a5be0), NI * 4);
    const L0 = s.label('軸索', [1.9, 0.6, 0.3]), L1 = s.label('髄鞘（巻きついた膜）', [0, 1.55, 0], { acc: true }), L2 = s.label('ランビエ絞輪', [-1.5, 1.15, 0], { acc: true }), L3 = s.label('髄鞘', [0, 1.55, 0]), L4 = s.label('興奮', [0, 0, 0], { acc: true }), L5 = s.label('活動電流', [0, 0, 0]);
    cur.renderOrder = 20; let grow = 0, op = 1;
    return (t, dt) => {
      const k = s.step, st = s.st; grow = k === 0 ? sm(0.4, 5.2, st) : 1; gGrow.setDrawRange(0, Math.floor(VN / 24 * grow) * 24);
      const th = Math.min(grow, 1) * TURN * TAU, r = AX + 0.03 + PIT * th / TAU + TH; if (k === 0) { sch[2].position.set(0, (r + 0.12) * Math.cos(th), (r + 0.12) * Math.sin(th)); sch[2].rotation.x = th; } else { sch[2].position.set(0, RO + 0.05, 0); sch[2].rotation.x = 0; }
      cx.forEach((x, i) => { if (i !== 2) sheath[i].visible = sch[i].visible = k > 0; }); capA.visible = k === 0; capA.position.x = 2.3; axon.scale.y = k === 0 ? 2.3 * 2 / 19 : 1; axon.position.x = 0;
      op += ((k === 2 ? 0.26 : 1) - op) * Math.min(1, dt * 4); mm.opacity = op; mm.depthWrite = op > 0.95; axon.material.opacity = k === 2 ? 0.5 : 1; axon.material.depthWrite = k !== 2; for (const m of sch) { m.material.opacity = op; m.children[0].material.opacity = op; }
      const DT = 0.95, u = k === 2 ? st % 5.6 : -9; let hot = -1;
      NODE.forEach((x, i) => { const a = u - 0.3 - i * DT, e = a < 0 ? 0 : sm(0, 0.18, a) * (1 - sm(0.55, 1.15, a)); glow[i].material.opacity = Math.max(e * 0.95, k === 1 ? 0.35 + 0.15 * Math.sin(t * 3) : 0); glow[i].visible = glow[i].material.opacity > 0.01; halo[i].material.opacity = e * 0.8; halo[i].visible = e > 0.01; halo[i].scale.setScalar(0.8 + 0.5 * sm(0, 0.8, a)); if (e > 0.5) hot = i; for (let j = 0; j < NI; j++) { const an = j / NI * TAU + i, f = clamp(a / 0.7 - (j % 3) * 0.12), rr = lerp(1.35, 0.2, f); na.put(i * NI + j, x + 0.14 * Math.sin(j * 2.4), rr * Math.cos(an), rr * Math.sin(an), a > -0.5 && a < 1.1 && k === 2 ? sm(-0.5, -0.2, a) * (1 - sm(0.8, 1.1, a)) : 0); } }); na.done();
      const c = (u - 0.45) / DT, seg = Math.floor(c), f = c - seg, on = k === 2 && seg >= 0 && seg < 3; cur.visible = on; if (on) { for (let j = 0; j < NC; j++) { const q = clamp(f * 1.7 - j / NC * 0.7), an = j * 2.4, rr = 0.24 * Math.sqrt((j % 7) / 7); cur.put(j, lerp(NODE[seg], NODE[seg + 1], q), rr * Math.cos(an), rr * Math.sin(an), q > 0 && q < 1 ? 1 : 0.0001); } cur.done(); }
      L0.show = k === 0; L1.show = k === 0; L1.at(-0.6, 1.2, 0); L2.show = k === 1; L3.show = k === 1; L3.at(1.1, -1.45, 0); L4.show = hot >= 0; if (hot >= 0) L4.at(NODE[hot], 1.2, 0); L5.show = on && f > 0.15 && f < 0.95; if (on) L5.at((NODE[seg] + NODE[seg + 1]) / 2, -1.6, 0);
    };
  },
});
