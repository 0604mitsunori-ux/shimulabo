// 雪の結晶：解説の3D図解（①水の分子が4つの手でつながり、上から見ると六角形 ②板・柱・骸晶・さやの立体の形）
import { THREE, figure, add, mat } from '../../assets/three/fig3d.js';
const R = Math.random, cl = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x)), V = (x, y, z = 0) => new THREE.Vector3(x, y, z), ez = x => { x = cl(x); return x * x * (3 - 2 * x); };

// ① 氷（ふつうの氷）の分子のならび。酸素どうしのきょりを 1 とする
figure('fig3d-1', {
  bg: 0x10233c, size: 6, fov: 22, hemi: 1.5, sunI: 2.3, swing: 0.16, phMin: -0.4, shadows: false, auto: 8, cam: { tgt: [0, 0.1, 0], dist: 8, th: 0.5, ph: 0.18 },
  steps: [
    { b: '4つの手', note: '氷の中の水の分子は、となりの4つの分子と手をつなぎます。手と手の間の角度は、どれも約109.5°。平らではなく、立体にのびています。', cam: { tgt: [0, 0.1, 0], dist: 8, th: 0.5, ph: 0.18 } },
    { b: '六角の輪', note: '決まった角度でつながると、6つの分子で1つの輪ができます。横から見ると、輪は少しでこぼこしています。', cam: { tgt: [0, 0, 0], dist: 8.6, th: 0.25, ph: 0.5 } },
    { b: '重なる', note: '同じならび方が、横にも上にもくり返されます。', cam: { tgt: [0, 0.6, 0], dist: 20, th: 0.5, ph: 0.35 } },
    { b: '真上から', note: '真上から見ると、ハチの巣のように六角形の輪がならんでいます。だから、結晶も六角形になります。', cam: { tgt: [0, 0.6, 0], dist: 29, th: 0.0, ph: 1.5 } },
  ],
  build(s) {
    const a = 1.63299, c = 2.66667, B = [];                                       // 六方晶の氷（酸素の位置）
    const A1 = [a, 0], A2 = [-a / 2, a * Math.sqrt(3) / 2], at = [[1 / 3, 2 / 3, 1 / 16], [2 / 3, 1 / 3, -1 / 16], [2 / 3, 1 / 3, 9 / 16], [1 / 3, 2 / 3, 7 / 16]], O = [], CT = []; for (let m = -2; m <= 2; m++) for (let n = -2; n <= 2; n++) if (Math.abs(m - n) <= 2) CT.push([m * A1[0] + n * A2[0], n * A2[1]]);      // 六角の輪19こ分
    for (let i = -5; i <= 5; i++) for (let j = -5; j <= 5; j++) for (let k = -1; k <= 1; k++) for (const q of at) { const u = q[0] + i, v = q[1] + j, x = u * A1[0] + v * A2[0], z = v * A2[1], y = (q[2] + k) * c; if (y < -0.3 || y > 1.7) continue; if (!CT.some(e => Math.hypot(x - e[0], z - e[1]) < 1.0)) continue; O.push({ p: V(x, y, z), n: [] }); }
    for (let i = 0; i < O.length; i++) for (let j = i + 1; j < O.length; j++) if (Math.abs(O[i].p.distanceTo(O[j].p) - 1) < 0.03) { const b = { i, j, d: R() < 0.5 }; B.push(b); O[i].n.push(b); O[j].n.push(b); }
    // はしの分子は、外側へ向いた手も数に入れる
    const DN = o => { const r = o.n.map(b => O[b.i] === o ? O[b.j].p.clone().sub(o.p) : O[b.i].p.clone().sub(o.p)); return r; };
    const own = (b, i) => (b.i === i) === b.d, out = i => O[i].n.reduce((q, b) => q + (own(b, i) ? 1 : 0), 0) + (O[i].free || 0); O.forEach((o, i) => { o.miss = 4 - o.n.length; o.free = 0; });
    const cost = i => { const n = O[i].n.reduce((q, b) => q + (own(b, i) ? 1 : 0), 0); return n > 2 ? (n - 2) ** 2 : n + O[i].miss < 2 ? (2 - n - O[i].miss) ** 2 : 0; };
    for (let k = 0; k < 30000; k++) { const b = B[Math.floor(R() * B.length)], e = cost(b.i) + cost(b.j); b.d = !b.d; if (cost(b.i) + cost(b.j) > e) b.d = !b.d; }       // 1つの手に水素は1つ、1つの分子に水素は2つ
    // 中心の分子（4つともつながっているもの）と、その分子をふくむ六角の輪
    const mid = O.map((o, i) => [i, o]).filter(q => q[1].n.length === 4).sort((p, q) => p[1].p.length() - q[1].p.length())[0], c0 = mid[1], near = new Set([mid[0]]); c0.n.forEach(b => near.add(b.i === mid[0] ? b.j : b.i));
    // 輪の中心：原点のまわりの6つ（同じ段）
    const RC = V(0, 0, 0), ring = O.map((o, i) => [i, Math.hypot(o.p.x - RC.x, o.p.z - RC.z), Math.abs(o.p.y)]).filter(q => q[1] < 1.0 && q[2] < 0.3).map(q => q[0]), rs = new Set(ring);
    const off = c0.p.clone(), root = new THREE.Group(); s.scene.add(root);
    const sph = (r, col, n, seg = 18) => { const m = new THREE.InstancedMesh(new THREE.SphereGeometry(r, seg, Math.round(seg * 0.7)), mat(col, { roughness: 0.35 }), n); m.frustumCulled = false; root.add(m); return m; };
    const mo = sph(0.2, 0xd9483b, O.length), mh = sph(0.115, 0xf5f7f9, O.length * 2, 14), st = new THREE.InstancedMesh(new THREE.CylinderGeometry(0.035, 0.035, 1, 10), mat(0x9fd0ea, { roughness: 0.5, emissive: 0x2a5a78, emissiveIntensity: 0.5 }), B.length); st.frustumCulled = false; root.add(st);
    // 水素の位置
    const H = []; O.forEach((o, i) => { const mine = o.n.filter(b => own(b, i)).map(b => O[b.i === i ? b.j : b.i].p.clone().sub(o.p).normalize()); const g = DN(o); const extra = []; if (o.n.length < 4) { const sum = V(0, 0); g.forEach(q => sum.add(q.clone().normalize())); if (o.n.length === 3) extra.push(sum.clone().multiplyScalar(-1).normalize()); else { const e = sum.lengthSq() > 0.01 ? sum.multiplyScalar(-1).normalize() : V(0, 1, 0), sd = V(g[0] ? g[0].x : 1, g[0] ? g[0].y : 0, g[0] ? g[0].z : 0).cross(g[1] || V(0, 1, 0.3)).normalize(); extra.push(e.clone().add(sd).normalize(), e.clone().sub(sd).normalize()); } } while (mine.length < 2 && extra.length) mine.push(extra.pop()); mine.slice(0, 2).forEach(d => H.push({ i, d })); });
    // 六角形のわく（真上から見たとき）
    const hx = []; for (let i = 0; i < 6; i++) { const q = i / 6 * Math.PI * 2; hx.push(V(Math.cos(q) * 5.1, 1.75, Math.sin(q) * 5.1)); } const fr = new THREE.Group(); s.scene.add(fr); const fm = new THREE.MeshBasicMaterial({ color: 0xffd76a, transparent: true, opacity: 0, toneMapped: false }); hx.forEach((p, i) => { const q = hx[(i + 1) % 6], m = new THREE.Mesh(new THREE.CylinderGeometry(0.055, 0.055, p.distanceTo(q), 10), fm); m.position.copy(p).lerp(q, 0.5); m.quaternion.setFromUnitVectors(V(0, 1, 0), q.clone().sub(p).normalize()); fr.add(m); const e = new THREE.Mesh(new THREE.SphereGeometry(0.055, 10, 8), fm); e.position.copy(p); fr.add(e); });
    const la = s.label('約109.5°', [0, 0, 0], { acc: true }), l1 = s.label('酸素', [0, 0, 0], { pri: 1 }), l2 = s.label('水素', [0, 0, 0], {}), l3 = s.label('六角の輪', [0, 0.55, 0], { acc: true }), l4 = s.label('六角形のならび', [0, 1.8, 5.5], { acc: true });
    const w = O.map((o, i) => near.has(i) ? 1 : 0), far = O.map(o => o.p.length()), M = new THREE.Matrix4(), Q = new THREE.Quaternion(), S = V(1, 1, 1), p = V(0, 0), q = V(0, 0), up = V(0, 1, 0), pos = V(0, 0);
    return (t, dt) => {
      const i = s.step, k = Math.min(1, dt * 3 + (dt ? 0 : 1)); pos.copy(i === 0 ? off : RC).multiplyScalar(-1); root.position.lerp(pos, k); fm.opacity += ((i === 3 ? 0.95 : 0) - fm.opacity) * k; fr.visible = fm.opacity > 0.03;
      O.forEach((o, n) => { const g = i === 0 ? (near.has(n) ? 1 : 0) : i === 1 ? (rs.has(n) ? 1 : 0) : (s.st > far[n] * 0.32 ? 1 : 0); w[n] += (g - w[n]) * Math.min(1, dt * 5 + (dt ? 0 : 1)); const z = Math.max(0.0001, w[n]); M.makeScale(z, z, z); M.setPosition(o.p); mo.setMatrixAt(n, M); });
      H.forEach((h, n) => { const z = Math.max(0.0001, w[h.i]); p.copy(O[h.i].p).addScaledVector(h.d, 0.27); M.makeScale(z, z, z); M.setPosition(p); mh.setMatrixAt(n, M); });
      B.forEach((b, n) => { const z = Math.max(0.0001, Math.min(w[b.i], w[b.j])); p.copy(O[b.i].p); q.copy(O[b.j].p).sub(p); Q.setFromUnitVectors(up, q.clone().normalize()); p.addScaledVector(q, 0.5); S.set(z, Math.max(0.0001, z), z); M.compose(p, Q, S); st.setMatrixAt(n, M); });
      mo.instanceMatrix.needsUpdate = mh.instanceMatrix.needsUpdate = st.instanceMatrix.needsUpdate = true;
      la.show = l1.show = l2.show = i === 0; l3.show = i === 1; l4.show = i === 3;
      if (i === 0) { const n = c0.n.map(b => O[b.i === mid[0] ? b.j : b.i].p.clone().sub(off)).sort((x, y) => y.x - x.x); la.at((n[0].x + n[1].x) * 0.36, (n[0].y + n[1].y) * 0.36 - 0.05, (n[0].z + n[1].z) * 0.36); const nb = [...near].filter(e => e !== mid[0]), rt = nb.reduce((a, e) => O[e].p.x > O[a].p.x ? e : a), tpn = nb.reduce((a, e) => O[e].p.y > O[a].p.y ? e : a), h = H.filter(e => e.i === tpn).sort((a, b) => b.d.x - a.d.x)[0]; p.copy(O[rt].p).sub(off); l1.at(p.x + 0.1, p.y + 0.26, p.z); if (h) { p.copy(O[tpn].p).sub(off).addScaledVector(h.d, 0.3); l2.at(p.x + 0.42, p.y - 0.02, p.z); } }
    };
  },
});

// ② 形の名前と立体。横に育つと板、たてに育つと柱。水蒸気がふえるほど、中がくぼむ
figure('fig3d-2', {
  bg: 0x18324f, size: 6, fov: 28, hemi: 1.5, sunI: 2.6, swing: 0.22, phMin: -0.5, auto: 7, cam: { tgt: [0, 0, 0], dist: 9.6, th: 0.5, ph: 0.42 },
  steps: [
    { b: '角板', note: '横へ横へと育った、うすい六角形の板です。気温が−2℃くらいのときの形。', cam: { ph: 0.62, dist: 9.6 } },
    { b: '角柱', note: 'たてに育った、六角形のえんぴつのような柱です。気温−4〜−10℃で、水蒸気が少ないときの形。', cam: { ph: 0.42, dist: 9.6 } },
    { b: '骸晶角柱', note: '水蒸気がふえると、ふちや角が先に育って、柱の両はしのまん中がくぼみます。', cam: { ph: 0.62, dist: 9.6 } },
    { b: 'さや', note: 'もっと水蒸気が多いと、細長くのびて、中が空いたつつのようになります。', cam: { ph: 0.5, dist: 11.4 } },
  ],
  build(s) {
    const ice = new THREE.MeshStandardMaterial({ color: 0xb4e0ff, roughness: 0.12, metalness: 0.05, transparent: true, opacity: 0.5, side: THREE.DoubleSide, depthWrite: false, flatShading: true, emissive: 0x4fa3d8, emissiveIntensity: 0.4 }), lm = new THREE.LineBasicMaterial({ color: 0xffffff, transparent: true, opacity: 0.9 });
    const prof = P => { const g = new THREE.LatheGeometry(P.map(q => new THREE.Vector2(...q)), 6); return g; }, G = [];
    const mk = (geo, ed) => { const g = new THREE.Group(), m = new THREE.Mesh(geo, ice); m.castShadow = true; g.add(m, new THREE.LineSegments(new THREE.EdgesGeometry(ed || geo, 12), lm)); s.scene.add(g); g.visible = false; G.push(g); return g; };
    mk(new THREE.CylinderGeometry(1.75, 1.75, 0.24, 6)); mk(new THREE.CylinderGeometry(0.78, 0.78, 2.9, 6));
    mk(prof([[0.001, 0.3], [0.62, 1.45], [0.78, 1.45], [0.78, -1.45], [0.62, -1.45], [0.001, -0.3]])); mk(prof([[0.001, 0.12], [0.3, 0.55], [0.36, 1.95], [0.47, 1.95], [0.47, -1.95], [0.36, -1.95], [0.3, -0.55], [0.001, -0.12]]));
    // 水蒸気の粒：形の育つ方へくっつく
    const n = 150, vp = new THREE.InstancedMesh(new THREE.SphereGeometry(0.035, 8, 6), new THREE.MeshBasicMaterial({ color: 0xa8e4ff, toneMapped: false }), n), M = new THREE.Matrix4(), P = Array.from({ length: n }, () => ({ a: R() * 6.283, u: R(), k: R(), s: R() < 0.5 ? 1 : -1 })); vp.frustumCulled = false; s.scene.add(vp);
    const CNT = [50, 40, 90, 150], l0 = s.label('横へ育つ', [2.35, 0.35, 0], { acc: true }), l1 = s.label('たてに育つ', [0, 1.9, 0], { acc: true }), l2 = s.label('まん中がくぼむ', [0.2, 1.75, 0], { acc: true }), l3 = s.label('中が空いている', [0, 2.2, 0], { acc: true }), lv = s.label('水蒸気', [-2.5, 0.9, 0], { dk: true }), a = V(0, 0), b = V(0, 0);
    const TIP = [[1.75, 0], [0.4, 1.45], [0.72, 1.45], [0.42, 1.95]];
    return (t, dt) => {
      const i = s.step, u = ez(s.st / 2.4); G.forEach((g, j) => { g.visible = j === i; if (j !== i) return; if (j === 0) g.scale.set(0.25 + 0.75 * u, 1, 0.25 + 0.75 * u); else { const w = j === 3 ? 1 : 0.55 + 0.45 * u; g.scale.set(w, 0.2 + 0.8 * u, w); } g.rotation.y = t * 0.28; });
      vp.count = CNT[i]; for (let j = 0; j < CNT[i]; j++) { const o = P[j], v = (o.u + t * 0.22) % 1, tp = TIP[i], sc = G[i].scale; if (i === 0) { b.set(Math.cos(o.a) * tp[0] * sc.x, (o.k - 0.5) * 0.2, Math.sin(o.a) * tp[0] * sc.x); a.copy(b).multiplyScalar(1.9); a.y += (o.k - 0.5) * 1.6; } else { const r = tp[0] * (0.75 + 0.25 * o.k); b.set(Math.cos(o.a) * r, o.s * tp[1] * sc.y, Math.sin(o.a) * r); a.set(Math.cos(o.a) * (r + 1.1 * o.k + 0.3), o.s * (tp[1] * sc.y + 1.0 + o.k * 0.8), Math.sin(o.a) * (r + 1.1 * o.k + 0.3)); } a.lerp(b, v); const z = Math.min(1, v * 6, (1 - v) * 9); M.makeScale(z, z, z); M.setPosition(a); vp.setMatrixAt(j, M); } vp.instanceMatrix.needsUpdate = true;
      lv.at(i ? -1.5 : -2.5, i ? TIP[i][1] + 0.35 : 0.9, 0); l0.show = i === 0; l1.show = i === 1; l2.show = i === 2; l3.show = i === 3;
    };
  },
});
