// 雷：解説の3D図解（①雲の中で電気が分かれる ②先がけが道をつくり、つながると光る ③避雷針は電流を建物の外へ流す）
import { THREE, figure, add, mat, flow, tube } from '../../assets/three/fig3d.js';
import { arrow, sprite } from '../../assets/three/anim3d.js';
import { building, tree, house } from '../../assets/three/kit3d.js';
const cl = x => Math.max(0, Math.min(1, x)), mix = (a, b, k) => a + (b - a) * k, sm = x => { x = cl(x); return x * x * (3 - 2 * x); }, V = (x, y, z = 0) => new THREE.Vector3(x, y, z);
const rng = a => () => { a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
// もこもこの雲
function cloud(s, { y = 5, w = 3.2, d = 1.5, h = 0.9, n = 70, seed = 3, material }) {
  const R = rng(seed), im = new THREE.InstancedMesh(new THREE.SphereGeometry(1, 16, 12), material, n), M = new THREE.Matrix4(), q = new THREE.Quaternion(); im.frustumCulled = false; s.scene.add(im);
  for (let i = 0; i < n; i++) { const a = R() * 6.283, l = Math.sqrt(R()), up = R(), r = mix(0.45, 0.85, R()) * (1 - 0.35 * l) * (0.75 + h * 0.28); M.compose(V(Math.cos(a) * l * w * (1 - up * 0.42), y + up * h * 1.35, Math.sin(a) * l * d * (1 - up * 0.3)), q, new THREE.Vector3(r, r * 0.82, r)); im.setMatrixAt(i, M); } return im;
}
// ジグザグの道すじ：少し進むたびに向きが変わる。segs＝[始点, 終点, 時刻0〜1, 本流か]
function bolt(from, to, seed, { n = 26, jit = 0.34, br = 9 } = {}) {
  const R = rng(seed), P = [from.clone()], S = []; for (let i = 1; i < n; i++) { const k = i / n, e = Math.sin(k * Math.PI) ** 0.5; P.push(from.clone().lerp(to, k).add(V((R() - 0.5) * 2 * jit * e, (R() - 0.5) * 0.12, (R() - 0.5) * 2 * jit * e))); } P.push(to.clone()); for (let i = 0; i < n; i++) S.push([P[i], P[i + 1], i / n, true]);
  for (let b = 0; b < br; b++) { let i = 2 + Math.floor(R() * (n - 7)), p = P[i].clone(), t = i / n; const dir = V((R() - 0.5) * 2, -0.75 - R() * 0.4, (R() - 0.5) * 1.4).normalize(), m = 4 + Math.floor(R() * 6); for (let j = 0; j < m; j++) { const q = p.clone().add(dir.clone().multiplyScalar(0.17 + R() * 0.12)).add(V((R() - 0.5) * 0.2, 0, (R() - 0.5) * 0.2)); if (q.y < 0.5) break; t += 1 / n; S.push([p, q, Math.min(0.999, t), false]); p = q; } }
  return { P, S: S.sort((a, b) => a[2] - b[2]) };
}
function rods(s, S, r, color) { const m = new THREE.InstancedMesh(new THREE.CylinderGeometry(r, r, 1, 7), new THREE.MeshBasicMaterial({ color, toneMapped: false, transparent: true }), S.length), M = new THREE.Matrix4(), q = new THREE.Quaternion(), d = V(0, 0), Y = V(0, 1); m.frustumCulled = false; S.forEach(([a, b], i) => { d.subVectors(b, a); const l = d.length(); q.setFromUnitVectors(Y, d.normalize()); M.compose(a.clone().add(b).multiplyScalar(0.5), q, new THREE.Vector3(1, l * 1.12, 1)); m.setMatrixAt(i, M); }); s.scene.add(m); return m; }
const land = (s, c = 0x2b4038) => { const g = add(s, new THREE.CylinderGeometry(4.6, 4.7, 0.25, 72), mat(c, { roughness: 1 }), [0, -0.125, 0]); return g; };

// ① 雲の中の電気の分かれ方
figure('fig3d-1', {
  bg: 0x17233a, size: 7, fov: 30, hemi: 1.5, sunI: 1.7, swing: 0.1, phMin: 0, cam: { tgt: [0, 2.6, 0], dist: 14, th: 0.25, ph: 0.1 }, auto: 7,
  steps: [
    { b: 'ぶつかる', note: '雲の中の強い上向きの風で、小さな氷の粒と、大きめのあられがもまれて、何度もぶつかります。' },
    { b: '分かれる', note: 'ぶつかると電気が分かれます。小さな氷の粒は＋、あられは−の電気をもつようになります。' },
    { b: 'たまる', note: '軽い氷の粒は雲の上へ、重いあられは下へ。上に＋、下に−がたまり、地面には＋が集まります。' },
  ],
  build(s) {
    land(s, 0x35503f); for (const [x, z, k] of [[-2.6, 0.6, 0.8], [-3.2, -0.6, 1], [2.9, 0.4, 0.9]]) { const t = tree({ h: k }); t.position.set(x, 0, z); s.scene.add(t); } const hs = house({ s: 0.42 }); hs.position.set(1.7, 0, 0.9); hs.rotation.y = -0.4; s.scene.add(hs);
    const cm = mat(0xc9d4e6, { transparent: true, opacity: 0.1, depthWrite: false, roughness: 1 }); cloud(s, { y: 2.25, w: 2.9, d: 1.5, h: 2.35, n: 90, seed: 5, material: cm }).castShadow = false;
    const NI = 150, NG = 70, R = rng(11), ice = new THREE.InstancedMesh(new THREE.OctahedronGeometry(0.075), mat(0xffffff, { roughness: 0.25 }), NI), gr = new THREE.InstancedMesh(new THREE.IcosahedronGeometry(0.135, 1), mat(0xffffff, { roughness: 0.8 }), NG); for (const m of [ice, gr]) { m.frustumCulled = false; s.scene.add(m); }
    const pt = (y0, y1) => { const a = R() * 6.283, l = Math.sqrt(R()), y = mix(y0, y1, R()), w = 2.35 * (1 - 0.42 * cl((y - 2.3) / 3.2)); return V(Math.cos(a) * l * w, y, Math.sin(a) * l * w * 0.5); };
    const A = Array.from({ length: NI }, () => ({ a: pt(2.4, 5.1), b: pt(4.35, 5.35), f: R() * 6.28 })), B = Array.from({ length: NG }, () => ({ a: pt(2.4, 5.1), b: pt(2.2, 3.2), f: R() * 6.28 }));
    const N0 = new THREE.Color(0xeaf3ff), PL = new THREE.Color(0xff5a48), MN = new THREE.Color(0x4a8dff), G0 = new THREE.Color(0xaab6c6), c = new THREE.Color(), M = new THREE.Matrix4(), Q = new THREE.Quaternion(), E = new THREE.Euler(), one = V(1, 1, 1), p = V(0, 0); for (let i = 0; i < NI; i++) ice.setColorAt(i, N0); for (let i = 0; i < NG; i++) gr.setColorAt(i, G0);
    const mk = (tx, col, L) => L.map(q => { const z = sprite(tx, { color: col, size: 0.95 }); z.position.set(...q); z.renderOrder = 5; s.scene.add(z); return z; }), sg = [...mk('＋', '#ffd9d2', [[-1.0, 5.0, 1.5], [0, 5.25, 1.6], [1.0, 4.95, 1.5]]), ...mk('−', '#d6e6ff', [[-1.5, 2.75, 1.7], [-0.5, 2.55, 1.8], [0.6, 2.7, 1.8], [1.6, 2.6, 1.6]])], gp = mk('＋', '#ff8f80', [[-1.6, 0.25, 1.6], [-0.7, 0.25, 2.0], [0.3, 0.25, 2.1], [1.3, 0.25, 1.9]]);
    const up = arrow(0x9fe0ff, 0.08); s.scene.add(up); up.set([3.35, 2.3, 0], [3.35, 4.7, 0]);
    const l0 = s.label('上向きの風', [3.0, 4.95, 0]), l1 = s.label('小さな氷の粒：＋', [-1.7, 5.75, 0.6], { acc: true }), l2 = s.label('あられ：−', [-2.6, 1.75, 0.9], { acc: true }), l3 = s.label('地面に＋が集まる', [-0.45, 0.3, 0.5], { dk: true }), l4 = s.label('氷の粒とあられ', [-1.6, 5.75, 0.6], { dk: true });
    let k = 0, h = 0; return (t, dt) => {
      const i = s.step; k += ([0, 0.5, 1][i] - k) * Math.min(1, dt * 1.25 + (dt ? 0 : 1)); h += ([0, 1, 1][i] - h) * Math.min(1, dt * 1.6 + (dt ? 0 : 1)); const w = 1 - 0.65 * k, put = (m, L, b0, b1, sp) => { L.forEach((q, j) => { p.copy(q.a).lerp(q.b, sm(k)); p.x += 0.28 * w * Math.sin(t * 1.3 * sp + q.f); p.y += 0.4 * w * Math.sin(t * 1.9 * sp + q.f * 2); p.z += 0.2 * w * Math.cos(t * 1.1 * sp + q.f); Q.setFromEuler(E.set(t + q.f, t * 0.7 + q.f, 0)); M.compose(p, Q, one); m.setMatrixAt(j, M); m.setColorAt(j, c.lerpColors(b0, b1, cl(h * 1.6 - (j % 10) * 0.06))); }); m.instanceMatrix.needsUpdate = m.instanceColor.needsUpdate = true; };
      put(ice, A, N0, PL, 1.25); put(gr, B, G0, MN, 0.8); sg.forEach(z => { z.visible = i === 2 && s.st > 0.8; }); gp.forEach((z, j) => { z.visible = i === 2 && s.st > 1 + j * 0.15; }); up.grow(0.8 + 0.2 * Math.sin(t * 3)); up.visible = l0.show = i < 2; l1.show = l2.show = i > 0; l4.show = i === 0; l3.show = i === 2;
    };
  },
});

// ② 先がけ → お迎え → 主雷撃
figure('fig3d-2', {
  bg: 0x0c1428, size: 7, fov: 30, hemi: 0.75, sunI: 0.8, swing: 0.1, phMin: 0, cam: { tgt: [0, 2.85, 0], dist: 13.6, th: 0.3, ph: 0.1 }, auto: 6,
  steps: [
    { b: '先がけ', note: '雲から出た弱い放電が、数十メートル進んでは止まり、また進みます。進むたびに向きが変わるので、ジグザグになります。' },
    { b: 'お迎え', note: '地面に近づくと、高い建物や木の先からも、上向きの放電がのびてきます。' },
    { b: '主雷撃', note: 'つながった瞬間、その道すじだけに強い電流が流れて、明るく光ります。ほかの枝は消えます。' },
  ],
  build(s) {
    const g = land(s), cm = mat(0x5b6680, { roughness: 1, emissive: 0x9fb4ff, emissiveIntensity: 0 }); cloud(s, { y: 5.0, w: 3.3, d: 1.6, h: 0.8, n: 80, seed: 8, material: cm });
    const b = building({ floors: 6, w: 0.85, d: 0.8, fh: 0.22, color: 0x8794a6 }); b.position.set(0.9, 0, 0.1); s.scene.add(b); for (const [x, z, h] of [[-1.9, 0.6, 0.9], [-2.5, -0.5, 1.1], [2.7, 0.5, 0.9]]) { const t = tree({ h, color: 0x4f7a55 }); t.position.set(x, 0, z); s.scene.add(t); } for (const [x, z] of [[-0.8, 1.3], [2.0, 1.4]]) { const h = house({ s: 0.36 }); h.position.set(x, 0, z); h.rotation.y = 0.3; s.scene.add(h); }
    const J = V(0.75, 2.05, 0.1), top = V(0.9, 1.4, 0.1), L = bolt(V(-0.5, 4.75, 0), J, 21, { br: 13 }), U = bolt(top, J, 5, { n: 5, jit: 0.1, br: 0 }), U2 = bolt(V(-2.5, 1.08, -0.5), V(-2.35, 1.6, -0.45), 9, { n: 4, jit: 0.1, br: 0 });
    const lead = rods(s, L.S, 0.022, 0xb9a4ff), up = rods(s, U.S, 0.024, 0xffb27a), up2 = rods(s, U2.S, 0.02, 0xffb27a), path = [...L.P.slice().reverse()], mainS = [...U.S, ...L.S.filter(q => q[3])], main = rods(s, mainS, 0.07, 0xffffff), halo = rods(s, mainS, 0.18, 0x8fb0ff);
    const tip = new THREE.Mesh(new THREE.SphereGeometry(0.075, 14, 10), new THREE.MeshBasicMaterial({ color: 0xe9dcff, toneMapped: false })); s.scene.add(tip); const cur = flow(s, [top, J, ...path.slice(1)], { n: 11, color: 0xffc93a, size: 0.12, speed: 0.6, glow: true }), pl = new THREE.PointLight(0xaec4ff, 0, 14); pl.position.set(0.2, 2.8, 1.4); s.scene.add(pl);
    const la = s.label('先がけの放電', [-2.3, 3.5, 0], { acc: true }), lb = s.label('お迎えの放電', [2.35, 2.0, 0], { acc: true }), lc = s.label('強い電流は 地面側から雲へ', [0.2, 5.0, 1.6], { acc: true }), mains = L.S.filter(q => q[3]);
    return (t, dt) => {
      const i = s.step, u = s.st; let pr = 1; if (i === 0) { const x = (u % 4.6) / 3.4, k = Math.min(1, x) * 11; pr = Math.min(1, (Math.floor(k) + sm((k % 1) * 3)) / 11) * 0.86; } else if (i === 1) pr = 0.86 + 0.1 * sm(u / 1.6);
      let n = 0; while (n < L.S.length && L.S[n][2] < pr) n++; const f = i === 2 ? Math.exp(-(u % 2.8) * 2.2) : 0; lead.count = i === 2 ? L.S.length : n; lead.material.opacity = i === 2 ? Math.max(0, 0.75 - u * 0.9) : 0.95; lead.visible = lead.material.opacity > 0.02;
      const m = mains[Math.min(mains.length - 1, Math.max(0, Math.ceil(pr * 26) - 1))]; tip.position.copy(m[1]); tip.visible = i < 2; const uk = i === 1 ? sm((u - 0.4) / 1.4) : 0; up.count = Math.ceil(uk * 4); up2.count = Math.ceil(uk * 3); up.visible = up2.visible = uk > 0.05; if (i === 2 && u < 0.8) { up2.visible = true; up2.count = 3; }
      main.visible = halo.visible = i === 2; main.material.opacity = 0.55 + 0.45 * f; halo.material.opacity = 0.14 + 0.36 * f; cur.on = i === 2; cur.mesh.visible = cur.on; pl.intensity = f * 60; cm.emissiveIntensity = f * 0.5; la.show = i === 0; lb.show = i === 1; lc.show = i === 2;
    };
  },
});

// ③ 避雷針
figure('fig3d-3', {
  bg: 0x121c33, size: 6, fov: 30, hemi: 0.95, sunI: 1.3, swing: 0.12, phMin: 0, cam: { tgt: [0, 2.3, 0], dist: 13, th: 0.5, ph: 0.2 }, auto: 7,
  steps: [
    { b: '受けとめる', note: '避雷針は、雷を遠ざけるものではありません。高くとがった先で、雷を先に受けとめます。' },
    { b: '外へ流す', note: '電流は、建物の外を通る導線から地面へ流れます。建物の中を通さないので、建物を守れます。' },
  ],
  build(s) {
    land(s, 0x33463c).scale.set(0.85, 1, 0.85); add(s, new THREE.CylinderGeometry(3.9, 3.5, 0.9, 60), mat(0x6d5238, { roughness: 1 }), [0, -0.7, 0]);
    const b = building({ floors: 7, w: 1.9, d: 1.5, fh: 0.32, color: 0xa9b6c4 }), H = 7 * 0.32 + 0.06; s.scene.add(b); const cu = mat(0xc9814a, { metalness: 0.4, roughness: 0.4 }), tipP = V(0, H + 1.05, 0); add(s, new THREE.CylinderGeometry(0.035, 0.055, 0.95, 14), cu, [0, H + 0.48, 0]); add(s, new THREE.ConeGeometry(0.05, 0.22, 14), cu, [0, H + 1.0, 0]);
    const W = [V(0, H + 1.0, 0), V(0, H + 0.45, 0), V(0.02, H + 0.06, 0.05), V(0.55, H + 0.06, 0.45), V(1.03, H + 0.03, 0.72), V(1.06, H - 0.3, 0.86), V(1.06, 1.1, 0.86), V(1.06, 0.0, 0.86), V(1.06, -0.5, 0.86)]; tube(s, W, { r: 0.035, color: 0xc9814a }); add(s, new THREE.BoxGeometry(0.5, 0.42, 0.06), cu, [1.06, -0.62, 0.86]);
    const L = bolt(V(-0.7, 5.6, -0.2), tipP, 31, { n: 16, jit: 0.24, br: 5 }), mS = L.S.filter(q => q[3]), main = rods(s, mS, 0.045, 0xffffff), halo = rods(s, mS, 0.13, 0x8fb0ff), sub = rods(s, L.S.filter(q => !q[3]), 0.02, 0xb9a4ff); const cm = mat(0x5b6680, { roughness: 1, emissive: 0x9fb4ff, emissiveIntensity: 0 }); cloud(s, { y: 5.6, w: 3, d: 1.4, h: 0.6, n: 60, seed: 4, material: cm });
    const E = flow(s, W, { n: 20, color: 0xffd84a, size: 0.09, speed: 0.4, glow: true }), G = [[0.9, 0, 1.0], [-0.7, 0, 0.8], [2.6, 0, 0.7], [3.0, 0, -0.5]].map(d => flow(s, [[1.06, 0.06, 0.9], [1.06 + (d[0] - 1.06) * 0.5, 0.06, 0.9 + d[2] * 0.6 + 0.2], [d[0], 0.06, 0.9 + d[2] * 1.2 + 0.4]], { n: 8, color: 0xffd84a, size: 0.065, speed: 0.4, glow: true })), pl = new THREE.PointLight(0xaec4ff, 0, 12); pl.position.set(-0.4, 4.2, 1.5); s.scene.add(pl);
    const lh = s.label('避雷針', [0.75, H + 0.95, 0], { acc: true }), lw = s.label('建物の外の導線', [2.1, 1.1, 0.9], { acc: true }), lg = s.label('地面へにげる', [2.75, 0.0, 0.5], { dk: true });
    return (t, dt) => { const i = s.step, u = s.st % 2.6, f = Math.exp(-u * 2.4); main.visible = halo.visible = sub.visible = true; main.material.opacity = 0.4 + 0.6 * f; halo.material.opacity = 0.1 + 0.36 * f; sub.material.opacity = 0.65 * f; pl.intensity = f * 45; cm.emissiveIntensity = f * 0.5; E.on = i === 1; E.mesh.visible = E.on; G.forEach(g => { g.on = i === 1 && s.st > 0.8; g.mesh.visible = g.on; }); lw.show = lg.show = i === 1; };
  },
});
