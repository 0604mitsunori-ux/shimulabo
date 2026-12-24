// 遺伝の規則性：解説の3D図解。Aa×Aa で、対の遺伝子が分かれる → 1つずつ出会う → 4とおりのうち3つにAが入る → 丸3：しわ1
import { THREE, figure, mat, add } from '../../assets/three/fig3d.js';
import { sprite } from '../../assets/three/anim3d.js';
import { rbox } from '../../assets/three/kit3d.js';
const PI = Math.PI, clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), lerp = (a, b, k) => a + (b - a) * k, sm = (a, b, x) => { x = clamp((x - a) / (b - a)); return x * x * (3 - 2 * x); };
const CA = 0xe0662f, Ca = 0x3f78c2, CX = [-0.05, 1.75], CZ = [-0.45, 1.3], HZ = -2.05, HX = -1.95;
const back = k => { const c = 1.70158; k = clamp(k); return 1 + (c + 1) * Math.pow(k - 1, 3) + c * Math.pow(k - 1, 2); };
figure('fig3d-1', {
  bg: 0xe9f1e4, size: 5, fov: 32, hemi: 1.7, sunI: 2.0, swing: 0.08, phMin: 0.1,
  cam: { tgt: [0.05, 0.1, -0.22], dist: 8.6, th: 0.0, ph: 0.92 }, auto: 8,
  steps: [
    { b: '分かれる', note: '子（Aa）がもつAとaは、生殖細胞ができるときに分かれます。だから、Aをもつものとaをもつものが、1：1でできます（分離の法則）。' },
    { b: '出会う', note: '精細胞と卵細胞が1つずつ出会って、また2つでひと組になります。組み合わせは4とおりで、どれも同じ起こりやすさです。' },
    { b: '種子の形', note: 'Aが1つでもあれば丸い種子、aが2つそろったときだけ、しわのある種子になります。だから、丸3：しわ1です。' },
  ],
  build(s) {
    const S = s.scene, tb = add(s, rbox(6.4, 0.16, 5.3, 0.06), 0xd9c7a2, [0.05, -0.1, -0.25]); tb.castShadow = false;
    // 遺伝子がのっている染色体（模式）：棒と、遺伝子の場所の帯と、文字
    const gene = big => { const g = new THREE.Group(); S.add(g); const c = big ? CA : Ca, b = add(s, new THREE.CapsuleGeometry(0.105, 0.42, 8, 20), mat(0xf6efe2, { roughness: 0.5 }), [0, 0.32, 0], g); add(s, new THREE.CylinderGeometry(0.118, 0.118, 0.2, 24), c, [0, 0.38, 0], g); const q = sprite(big ? 'A' : 'a', { color: '#ffffff', bg: big ? '#e0662f' : '#3f78c2', size: 0.42 }); q.position.set(0, 0.86, 0); q.material.depthTest = false; q.renderOrder = 9; g.add(q); b.receiveShadow = false; return g; };
    const cell = (c, r) => { const m = new THREE.Mesh(new THREE.SphereGeometry(r, 40, 26), mat(c, { transparent: true, opacity: 0.34, roughness: 0.15, depthWrite: false })); m.scale.y = 0.42; m.renderOrder = 4; m.position.y = 0.18; S.add(m); return m; };
    // もとの細胞（Aa）と、分かれた生殖細胞
    const MC = 0x5aa6c8, FC = 0xe59aa8, pM = cell(MC, 0.86), pF = cell(FC, 0.86); pM.position.set((CX[0] + CX[1]) / 2, 0.18, HZ); pF.position.set(HX, 0.18, (CZ[0] + CZ[1]) / 2);
    const gm = [0, 1].map(i => ({ c: cell(MC, 0.5), g: gene(i === 0) })), gf = [0, 1].map(i => ({ c: cell(FC, 0.5), g: gene(i === 0) }));
    // 4つのマス
    const ti = [], tk = [], pe = []; const wr = (() => { const g = new THREE.SphereGeometry(0.4, 90, 64), p = g.attributes.position, v = new THREE.Vector3(); for (let i = 0; i < p.count; i++) { v.fromBufferAttribute(p, i).normalize(); const n = Math.abs(Math.sin(v.x * 3.9 + 1.5 * Math.sin(v.y * 3.4) + v.z * 2.4)) * 0.5 + Math.abs(Math.sin(v.z * 4.6 + 1.4 * Math.sin(v.x * 4.2) + v.y * 3.2)) * 0.5; v.multiplyScalar(0.4 * (0.78 + 0.27 * Math.pow(n, 0.7)) * (1 + 0.06 * Math.sin(v.x * 3 + 1))); p.setXYZ(i, v.x, v.y * 0.92, v.z * 1.04); } g.computeVertexNormals(); return g; })();
    for (let r = 0; r < 2; r++) for (let c = 0; c < 2; c++) { const t = add(s, rbox(1.62, 0.1, 1.58, 0.05), mat(0xfbf8ef), [CX[c], 0.03, CZ[r]]); t.castShadow = false; ti.push(t); tk.push([gene(c === 0), gene(r === 0)]); const q = new THREE.Group(); q.position.set(CX[c], 0.48, CZ[r]); S.add(q); const aa = r && c; const b = add(s, aa ? wr : new THREE.SphereGeometry(0.39, 50, 36), mat(0xd8c65a, { roughness: aa ? 0.7 : 0.38 }), [0, 0, 0], q); if (!aa) { const h = add(s, new THREE.SphereGeometry(0.06, 14, 10), 0x8d7a35, [0.05, 0.06, 0.37], q); h.scale.set(1.6, 0.8, 0.5); } b.rotation.y = 0.5; pe.push(q); }
    const NM = ['AA 丸', 'Aa 丸', 'Aa 丸', 'aa しわ'], LP = NM.map((n, i) => s.label(n, [CX[i % 2] - (i === 3 ? 0.5 : 0), 0.12, CZ[i >> 1] + 0.98], { acc: i < 3, pri: 2 })), LM = s.label('精細胞', [CX[1] + 1.0, 0.35, HZ]), LF = s.label('卵細胞', [HX, 0.3, CZ[1] + 0.95]), PM = s.label('子 Aa（花粉をつくる）', [CX[1] - 0.9, 0.4, HZ + 1.0]), PF = s.label('子 Aa（卵細胞をつくる）', [HX + 0.5, 0.3, CZ[1] + 0.95]), cp = new THREE.Color(0xfbf8ef), cr = new THREE.Color(0xf7d9b8), cb = new THREE.Color(0xc4d8f0);
    let sp = 0, jn = 0, pk = 0;
    return (t, dt) => {
      const k = s.step, go = (v, g, r) => { const d = g - v; return v + Math.sign(d) * Math.min(Math.abs(d), dt * r); }; sp = go(sp, k > 0 ? 1 : (s.st > 1.8 ? 1 : 0), k === 0 && s.st < 0.5 ? 9 : 0.55); jn = go(jn, k > 0 ? 1 : 0, k > 0 ? 0.42 : 3); pk = go(pk, k > 1 ? 1 : 0, k > 1 ? 0.55 : 3);
      const e = sm(0, 1, sp), mx = (CX[0] + CX[1]) / 2, mz = (CZ[0] + CZ[1]) / 2; pM.material.opacity = pF.material.opacity = 0.34 * (1 - e); pM.visible = pF.visible = e < 0.98; pM.scale.set(1 + 0.45 * e, 0.42, 1); pF.scale.set(1, 0.42, 1 + 0.45 * e);
      gm.forEach((o, i) => { const x = lerp(mx + (i ? 0.3 : -0.3), CX[i], e); o.g.position.set(x, 0.05 + 0.03 * Math.sin(t * 2 + i), HZ); o.c.position.set(x, 0.18, HZ); o.c.material.opacity = 0.36 * e; }); gf.forEach((o, i) => { const z = lerp(mz + (i ? 0.34 : -0.34), CZ[i], e); o.g.position.set(HX, 0.05 + 0.03 * Math.sin(t * 2 + i + 2), z); o.c.position.set(HX, 0.18, z); o.c.material.opacity = 0.36 * e; });
      for (let i = 0; i < 4; i++) { const c = i % 2, r = i >> 1, j = sm(0.06 + i * 0.13, 0.5 + i * 0.13, jn), arc = Math.sin(j * PI) * 0.55, q = sm(i * 0.12, i * 0.12 + 0.5, pk), a = tk[i][0], b = tk[i][1], z = lerp(1, 0.72, q), o1 = -lerp(0.22, 0.56, q), o2 = lerp(0.22, -0.28, q), oa = i === 1 ? o2 : o1, ob = i === 1 ? o1 : o2; a.visible = b.visible = j > 0.01; a.position.set(lerp(CX[c], CX[c] + oa, j), 0.08 + arc, lerp(HZ, CZ[r] + lerp(0.1, 0.32, q), j)); b.position.set(lerp(HX, CX[c] + ob, j), 0.08 + arc, lerp(CZ[r], CZ[r] + lerp(0.1, 0.32, q), j)); a.scale.setScalar(z); b.scale.setScalar(z);
        const g = back((pk - i * 0.12) / 0.45); pe[i].visible = pk > i * 0.12 + 0.01; pe[i].scale.setScalar(Math.max(0.001, g)); pe[i].position.x = CX[c] + 0.28; pe[i].position.z = CZ[r] - 0.12; pe[i].rotation.y = 0.25 * Math.sin(t * 0.8 + i); ti[i].material.color.copy(cp).lerp(i < 3 ? cr : cb, q); LP[i].show = q > 0.8; }
      LM.show = LF.show = e > 0.9; PM.show = PF.show = e < 0.2;
    };
  },
});
