// 流れる水：解説の3D図解。川の曲がった所を切った立体（手前の面＝曲がりのいちばん強い所）。時間がたつと外側がけずられ、内側に積もる
import { THREE, figure, add, mat } from '../../assets/three/fig3d.js';
import { tree } from '../../assets/three/kit3d.js';
import { arrow } from '../../assets/three/anim3d.js';
const R = Math.random, cl = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x)), sm = (a, b, x) => { x = cl((x - a) / (b - a)); return x * x * (3 - 2 * x); }, mix = (a, b, k) => a + (b - a) * k;
const W = 4.4, L = 6.2, TOP = 1.0, BASE = -1.15, WL = 0.42;                         // 台の半分の幅、奥行き、地面・底・水面の高さ
const cx = (z, T) => -0.25 + mix(0.55, 1.35, T) * Math.cos(Math.PI * z / L);           // 川のまん中の線（手前＝右へ曲がる外側が右）
const cv = z => Math.cos(Math.PI * z / L);                                               // 曲がりの向き（＋＝右が外側）
const HW = 1.25;                                                                         // 川はばの半分
// 地面の高さ：u＝まん中からの位置（外側が＋）
const bed = (x, z, T) => { const k = cv(z), as = k * mix(0.12, 1, T), d = x - cx(z, T), e = as >= 0 ? 1 : -1, u = d * e / HW, A = Math.abs(as); if (u > 1) return TOP - (1 - sm(1, mix(1.55, 1.08, A), u)) * mix(0.62, 0.62, A); if (u < -1) return TOP - (1 - sm(-1, -mix(1.55, 2.1, A), u)) * mix(0.62, 0.42, A); const m = mix(0, 0.52, A), p = u > m ? (u - m) / (1 - m) : (u - m) / (1 + m), dp = mix(0.72, 1.18, A), f = u > m ? 1 - Math.pow(p, mix(2.2, 5, A)) : 1 - Math.pow(-p, mix(2.2, 1.5, A)); return mix(TOP - (u > 0 ? 0.62 : mix(0.62, 0.42, A)), TOP - 0.62 - dp + 0.1, f); };
const speed = (x, z, T) => { const u = (x - cx(z, T)) / HW * Math.sign(cv(z) || 1), A = Math.abs(cv(z)); return cl(0.85 + 0.42 * u * A - 0.5 * Math.pow(Math.abs(u), 4), 0.15, 1.4); };
figure('fig3d-1', {
  bg: 0xd9ebf2, size: 7, fov: 30, hemi: 1.35, sunI: 2.3, swing: 0.08, phMin: 0.05, auto: 9, cam: { tgt: [0, 0.1, 0.7], dist: 14.2, th: -0.32, ph: 0.62 },
  steps: [
    { b: '曲がりはじめ', note: '川が曲がると、水は外側におしつけられるように流れます。青い点の動きを見ると、外側が速く、内側がおそいことが分かります。', cam: { tgt: [0, 0.1, 0.7], dist: 14.2, th: -0.32, ph: 0.62 } },
    { b: 'がけと川原', note: '外側では岸と川底がけずられて、深い川と急ながけになります。内側には石やすなが積もって、ゆるやかな川原ができます。', cam: { tgt: [0.15, 0.45, 2.2], dist: 11.6, th: -0.12, ph: 0.34 } },
    { b: '長い年月', note: 'けずる・積もるがくり返されて、川の曲がり方が大きくなっていきます。赤い線は、はじめの川岸です。', cam: { tgt: [0, 0.0, 0.4], dist: 16.4, th: -0.25, ph: 1.0 } },
  ],
  build(s) {
    const root = new THREE.Group(); root.position.z = 3.1; s.scene.add(root);        // 手前の面を z=3.1 に
    const NX = 88, NZ = 62, g = new THREE.PlaneGeometry(W * 2, L, NX, NZ); g.rotateX(-Math.PI / 2); g.translate(0, 0, -L / 2); g.setAttribute('color', new THREE.BufferAttribute(new Float32Array(g.attributes.position.count * 3), 3));
    const X0 = Array.from({ length: g.attributes.position.count }, (_, i) => g.attributes.position.getX(i)), ar = arrow(0x0b4f9a, 0.075); root.add(ar); ar.set([cx(-5.3, 0), 1.0, -5.3], [cx(-3.9, 0), 1.0, -3.9]);      // 川の線にそって目を曲げる（岸がぎざぎざにならない）
    const land = new THREE.Mesh(g, mat(0xffffff, { vertexColors: true, roughness: 0.95 })); land.castShadow = land.receiveShadow = true; root.add(land);
    const strip = (n, col, o = {}) => { const ge = new THREE.BufferGeometry(); ge.setAttribute('position', new THREE.BufferAttribute(new Float32Array((n + 1) * 6), 3)); const id = []; for (let i = 0; i < n; i++) { const a = i * 2; id.push(a, a + 2, a + 1, a + 2, a + 3, a + 1); } ge.setIndex(id); const m = new THREE.Mesh(ge, mat(col, { roughness: 0.95, side: THREE.DoubleSide, ...o })); m.frustumCulled = false; root.add(m); return ge; };
    const face = strip(120, 0xa87c50), side1 = strip(60, 0x95693f), side2 = strip(60, 0x95693f), wat = strip(120, 0x3f93d0, { transparent: true, opacity: 0.8, roughness: 0.2, emissive: 0x1f6fae, emissiveIntensity: 0.35 }), edge = strip(120, 0x5a3d22);
    const wm = mat(0x4aa3dc, { transparent: true, opacity: 0.62, roughness: 0.12, metalness: 0.05, depthWrite: false }), wg = new THREE.PlaneGeometry(W * 2, L, 1, 1); wg.rotateX(-Math.PI / 2); wg.translate(0, WL, -L / 2); root.add(new THREE.Mesh(wg, wm));
    // 地層の線（切り口の質感）
    for (const y of [-0.55, -0.85]) { const m = new THREE.Mesh(new THREE.BoxGeometry(W * 2, 0.025, 0.01), new THREE.MeshBasicMaterial({ color: 0x8b6238 })); m.position.set(0, y, 0.012); root.add(m); }
    // はじめの川岸（赤い線）
    const old = [-1, 1].map(q => { const p = []; for (let i = 0; i <= 30; i++) { const z = -L * i / 30; p.push(new THREE.Vector3(cx(z, 0) + q * HW * 1.3, TOP + 0.05, z)); } const m = new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(p), 60, 0.035, 8), new THREE.MeshBasicMaterial({ color: 0xe2432f, transparent: true, opacity: 0, toneMapped: false })); root.add(m); return m; });
    // 流れの点
    const n = 150, fl = new THREE.InstancedMesh(new THREE.SphereGeometry(0.055, 10, 8), new THREE.MeshBasicMaterial({ color: 0x0b4f9a, toneMapped: false }), n), M = new THREE.Matrix4(), F = Array.from({ length: n }, () => ({ u: (R() - 0.5) * 1.75, z: -R() * L })); fl.frustumCulled = false; root.add(fl);
    // けずられた土が、下流へ運ばれる
    const nd = 70, so = new THREE.InstancedMesh(new THREE.DodecahedronGeometry(0.07, 0), mat(0x8a5a2e, { roughness: 1 }), nd), S = Array.from({ length: nd }, () => ({ k: R(), z: -R() * 2.6, d: R() })); so.frustumCulled = false; root.add(so);
    // 内側の川原の石
    const ns = 130, st = new THREE.InstancedMesh(new THREE.IcosahedronGeometry(0.1, 1), mat(0xffffff, { roughness: 0.85 }), ns), Q = new THREE.Quaternion(), V3 = new THREE.Vector3(), Sc = new THREE.Vector3(), c = new THREE.Color(), P = Array.from({ length: ns }, (_, i) => { st.setColorAt(i, c.set([0xcfc6b4, 0xb9b0a0, 0xdcd3c0, 0xa79f92][i % 4])); const back = i % 5 > 2; return { z: back ? -L + R() * 2.3 : -R() * 2.3, u: -(0.72 + R() * 0.85), r: 0.6 + R() * 0.8, k: R() }; }); st.castShadow = true; st.receiveShadow = true; st.frustumCulled = false; root.add(st);
    const trees = [[-3.6, -1.2, 1.0], [-3.2, -3.0, 0.85], [3.5, -4.6, 1.05], [2.7, -5.4, 0.85], [3.9, -3.2, 0.8]].map(([x, z, h]) => { const t = tree({ h }); t.position.set(x, TOP, z); root.add(t); return t; });
    const wp = (x, y, z) => [x, y, z + 3.1], lo = s.label('外側：速い', wp(1.6, 1.3, 0.1), { acc: true }), li = s.label('内側：おそい', wp(-1.9, 1.35, 0.1), {}), le = s.label('けずられて、がけ・深い', wp(1.9, 1.6, 0), { acc: true }), lb = s.label('積もって、川原', wp(-1.8, 1.5, 0), { pri: 1 }), lr = s.label('はじめの川岸', wp(0, 1.2, -3), { pri: 1 }), ld = s.label('流れの向き', wp(-0.9, 1.35, -4.6), { dk: true });
    const cG = new THREE.Color(0x9cc07a), cS = new THREE.Color(0xe0cfa2), cB = new THREE.Color(0x8a5c34), cW = new THREE.Color(0x9a7a52), nor = new THREE.Vector3(); let T = 0, Tl = -1;
    const shape = () => {
      const p = g.attributes.position, co = g.attributes.color; for (let i = 0; i < p.count; i++) { const z = p.getZ(i), x = X0[i] + cx(z, T) * cl((W - Math.abs(X0[i])) / 1.8); p.setX(i, x); p.setY(i, bed(x, z, T)); } p.needsUpdate = true; g.computeVertexNormals(); const no = g.attributes.normal;
      for (let i = 0; i < p.count; i++) { const x = p.getX(i), y = p.getY(i), z = p.getZ(i), u = (x - cx(z, T)) / HW * Math.sign(cv(z) || 1), sl = 1 - no.getY(i); c.copy(cG); if (y < TOP - 0.02) { if (u < 0) c.lerp(cS, sm(0.02, 0.16, TOP - y) * (0.35 + 0.65 * Math.abs(cv(z)) * T)); if (u < 0 && y < TOP - 0.05) c.lerp(cW, 0.3 * (1 - T)); if (u >= 0) c.lerp(cB, sm(0.02, 0.2, TOP - y)); } if (sl > 0.35 && u > 0) c.lerp(cB, 0.8); if (y < WL) c.lerp(u < 0 ? cS : cW, 0.6); co.setXYZ(i, c.r, c.g, c.b); } co.needsUpdate = true;
      const F1 = (ge, n2, f) => { const q = ge.attributes.position; for (let i = 0; i <= n2; i++) { const r = f(i / n2); q.setXYZ(i * 2, r[0], r[1], r[2]); q.setXYZ(i * 2 + 1, r[0], r[3], r[2]); } q.needsUpdate = true; ge.computeVertexNormals(); };
      F1(face, 120, u => { const x = -W + u * W * 2; return [x, BASE, 0, bed(x, 0, T)]; }); F1(edge, 120, u => { const x = -W + u * W * 2, y = bed(x, 0, T); return [x, y - 0.06, 0.008, y]; }); F1(side1, 60, u => [-W, BASE, -L * u, bed(-W, -L * u, T)]); F1(side2, 60, u => [W, BASE, -L * u, bed(W, -L * u, T)]);
      F1(wat, 120, u => { const x = cx(0, T) - HW * 2.2 + u * HW * 4.4, y = Math.min(WL, bed(x, 0, T)); return [cl(x, -W, W), y, 0.006, WL]; });
      P.forEach((o, i) => { const e = Math.sign(cv(o.z) || 1), x = cx(o.z, T) + o.u * HW * e, y = bed(x, o.z, T), k = cl(T * 1.5 - o.k * 0.5) * o.r * Math.abs(cv(o.z)); Q.setFromEuler(new THREE.Euler(0, o.k * 6, 0)); M.compose(V3.set(x, y + 0.02, o.z), Q, Sc.set(Math.max(0.0001, k), Math.max(0.0001, k * 0.62), Math.max(0.0001, k * 0.85))); st.setMatrixAt(i, M); }); st.instanceMatrix.needsUpdate = true; if (st.instanceColor) st.instanceColor.needsUpdate = true;
    };
    return (t, dt) => {
      const i = s.step, G = [0, 0.8, 1][i]; T += cl(G - T, -dt * 0.9, dt * 0.34); if (dt === 0) T = G; if (Math.abs(T - Tl) > 0.004) { Tl = T; shape(); }
      F.forEach((o, j) => { const x = cx(o.z, T) + o.u * HW; const sp = speed(x, o.z, T); o.z += dt * sp * 1.25; if (o.z > 0) { o.z -= L; o.u = (R() - 0.5) * 1.75; } const y = WL + 0.03, z = (bed(x, o.z, T) < WL - 0.05 ? 1 : 0.0001) * Math.min(1, -o.z * 6, (L + o.z) * 4) * (0.7 + 0.45 * sp); M.makeScale(z, z * 0.6, z * (0.7 + 1.5 * sp)); M.setPosition(x, y, o.z); fl.setMatrixAt(j, M); }); fl.instanceMatrix.needsUpdate = true;
      const act = i === 0 ? 0 : 1; so.visible = !!act; if (act) S.forEach((o, j) => { const u = (o.k + t * 0.16) % 1, z0 = -0.3 - o.d * 2.4, x0 = cx(z0, T) + HW * 1.02, x1 = cx(Math.min(0, z0 + 2.4), T) + HW * mix(0.75, 0.2, o.d), z = Math.min(0, z0 + 2.4 * u * u), dr = sm(0, 0.25, u), y = mix(TOP - 0.12, Math.max(bed(mix(x0, x1, u), z, T) + 0.08, WL - 0.7), dr), k = Math.min(1, u * 10, (1 - u) * 6); M.makeScale(k, k, k); M.setPosition(mix(x0, x1, u), y, z); so.setMatrixAt(j, M); }); so.instanceMatrix.needsUpdate = true;
      old.forEach(m => { m.material.opacity += ((i === 2 ? 1 : 0) - m.material.opacity) * Math.min(1, dt * 3); m.visible = m.material.opacity > 0.03; });
      trees.forEach((o, j) => { o.position.y = bed(o.position.x, o.position.z, T); });
      lo.show = li.show = ld.show = ar.visible = i === 0; le.show = lb.show = i === 1; lr.show = i === 2; const X = cx(0, T); lo.at(X + 0.95, 1.15, 2.7); li.at(X - 1.3, 1.15, 2.7); le.at(X + 1.5, 1.25, 3.1); lb.at(X - 1.75, 1.3, 3.0); lr.at(cx(-0.6, 0) + HW * 1.3, 1.25, 2.4);
    };
  },
});
