// 空気と水：解説の3D図解。空気でっぽうのしくみ（とじこめる→おしちぢめる→飛び出す／中が水だと飛ばない）
import { THREE, figure, add, mat } from '../../assets/three/fig3d.js';
import { arrow } from '../../assets/three/anim3d.js';
const R = Math.random, cl = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x)), sm = x => { x = cl(x); return x * x * (3 - 2 * x); }, mix = (a, b, k) => a + (b - a) * k;
const RT = 0.62, XF = 2.35, XR = -2.35, END = 2.95, PW = 0.42;                          // つつの半径・前玉・後ろ玉の位置・つつの先・玉のあつみ
figure('fig3d-1', {
  bg: 0xe6eff2, size: 7, fov: 30, hemi: 1.45, sunI: 2.3, swing: 0.09, phMin: 0, auto: 8, cam: { tgt: [-0.1, 1.45, 0], dist: 13, th: 0.22, ph: 0.2 },
  steps: [
    { b: 'ふさぐ', note: 'つつの前と後ろを玉でふさぐと、中の空気は出られません。青いつぶが、とじこめた空気です。', cam: { tgt: [-0.1, 1.45, 0], dist: 13 } },
    { b: 'おしこむ', note: '後ろ玉をおすと、空気がおしちぢめられます。つぶの数は同じまま、間がつまって、おし返す力（赤い矢印）が大きくなります。', cam: { tgt: [0, 1.45, 0], dist: 12.2 } },
    { b: '飛び出す', note: 'おし返す力が、前玉をとめている力より大きくなると、前玉が勢いよく飛び出します。', cam: { tgt: [1.3, 1.45, 0], dist: 14.6 } },
    { b: '水だと', note: '水はおしちぢめられないので、力をためられません。おした分だけ前玉がすぐに出て、水がおし出されるだけです。', cam: { tgt: [0.2, 1.4, 0], dist: 13.8 } },
  ],
  build(s) {
    const Y = 1.55, root = new THREE.Group(); root.position.y = Y; s.scene.add(root);
    const top = add(s, new THREE.BoxGeometry(13, 0.3, 4.4), mat(0xcfa877, { roughness: 0.8 }), [0.8, -0.15, 0]); top.castShadow = false;
    for (const x of [-1.7, 1.7]) { add(s, new THREE.BoxGeometry(0.34, 0.75, 1.1), mat(0x7b8f99), [x, 0.37, 0]); const c = add(s, new THREE.TorusGeometry(RT + 0.12, 0.09, 12, 40, Math.PI), mat(0x7b8f99), [x, Y, 0]); c.rotation.set(0, Math.PI / 2, 0); c.rotation.order = 'YXZ'; c.rotation.z = Math.PI; }
    const glass = new THREE.MeshStandardMaterial({ color: 0xffffff, transparent: true, opacity: 0.26, roughness: 0.08, side: THREE.DoubleSide, depthWrite: false }), pipe = new THREE.Mesh(new THREE.CylinderGeometry(RT + 0.05, RT + 0.05, 6, 48, 1, true), glass); pipe.rotation.z = Math.PI / 2; root.add(pipe); for (const x of [-3, 3]) { const r = add(s, new THREE.TorusGeometry(RT + 0.05, 0.045, 12, 48), mat(0xb9c9d1, { roughness: 0.3 }), [x, 0, 0], root); r.rotation.y = Math.PI / 2; }
    const ball = () => { const g = new THREE.Group(), m = add(s, new THREE.CylinderGeometry(RT - 0.01, RT - 0.01, PW, 40), mat(0xf0a032, { roughness: 0.7 }), [0, 0, 0], g); m.rotation.z = Math.PI / 2; root.add(g); return g; }, bf = ball(), br = ball();
    const path = u => { const w = Math.max(0, u - 0.18); return [XF + u * 3.4, 0.25 * w - 0.42 * w * w, -w * 2.4]; }, gh = [0.32, 0.6, 0.88].map((u, j) => { const m = new THREE.Mesh(new THREE.CylinderGeometry(RT - 0.01, RT - 0.01, PW, 30), mat(0xf0a032, { transparent: true, opacity: 0.2 + j * 0.14, depthWrite: false })), g = new THREE.Group(), q = path(u); m.rotation.z = Math.PI / 2; g.add(m); g.position.set(q[0] + PW / 2, q[1], 0); g.rotation.z = q[2]; g.visible = false; root.add(g); g.userData.u = u; return g; });      // 飛んだあとの残像
    const rod = new THREE.Group(); root.add(rod); const r1 = add(s, new THREE.CylinderGeometry(0.13, 0.13, 3.1, 18), mat(0xb07a45), [-1.55, 0, 0], rod); r1.rotation.z = Math.PI / 2; const r2 = add(s, new THREE.CylinderGeometry(0.36, 0.36, 0.2, 26), mat(0x8d5f34), [-3.1, 0, 0], rod); r2.rotation.z = Math.PI / 2;
    // 空気のつぶ（数は変わらない）
    const n = 46, air = new THREE.InstancedMesh(new THREE.SphereGeometry(0.075, 16, 12), mat(0x2f7fe0, { roughness: 0.35 }), n), M = new THREE.Matrix4(), A = Array.from({ length: n }, () => ({ u: 0.03 + 0.94 * R(), a: R() * 6.283, r: Math.sqrt(R()) * (RT - 0.12), k: R() * 6.28, v: 0.6 + R() })); air.frustumCulled = false; root.add(air);
    // 水
    const wat = new THREE.Mesh(new THREE.CylinderGeometry(RT - 0.02, RT - 0.02, 1, 40), new THREE.MeshStandardMaterial({ color: 0x3fa7d6, transparent: true, opacity: 0.72, roughness: 0.15 })); wat.rotation.z = Math.PI / 2; root.add(wat);
    const nd = 130, drop = new THREE.InstancedMesh(new THREE.SphereGeometry(0.085, 12, 9), mat(0x3fa7d6, { roughness: 0.2, transparent: true, opacity: 0.85 }), nd), Dp = Array.from({ length: nd }, () => ({ u: R(), y: (R() - 0.5) * 1.0, z: (R() - 0.5) * 1.0, v: 0.55 + R() * 0.5 })); drop.frustumCulled = false; root.add(drop); const pud = add(s, new THREE.CylinderGeometry(1, 1, 0.02, 40), mat(0x5fb4dc, { roughness: 0.15, transparent: true, opacity: 0.8 }), [4.0, 0.01, 0]); pud.castShadow = false;
    const push = arrow(0x37505c, 0.09), fr = [-0.28, 0, 0.28].map(() => arrow(0xd6352b, 0.055)), bk = [-0.28, 0, 0.28].map(() => arrow(0xd6352b, 0.055)); root.add(push, ...fr, ...bk);
    const la = s.label('とじこめた空気', [0, Y + 0.75, 0], { acc: true }), lf = s.label('前玉', [XF, Y + 0.75, 0], {}), lr = s.label('後ろ玉', [XR, Y + 0.75, 0], {}), lp = s.label('おす', [-5, Y + 0.3, 0], { dk: true }), lk = s.label('おし返す力', [1.2, Y - 0.72, 0.6], { acc: true }), lg = s.label('勢いよく飛び出す', [4.6, Y + 0.95, 0], { acc: true }), lw = s.label('水はちぢまない', [0, Y + 0.75, 0], { acc: true });
    let xr = XR, xf = XF, fy = 0, rot = 0;
    return (t, dt) => {
      const i = s.step, q = s.st, k = Math.min(1, dt * 6 + (dt ? 0 : 1)); let r = XR, f = XF, y = 0, ro = 0, F = 0.12, free = false, wet = 0, p = 0;
      if (i === 1) { p = sm((q - 0.5) / 1.6); r = mix(XR, 0, p); }
      if (i === 2) { const c = q % 4.2; if (c < 1.3) { p = sm(c / 1.25); r = mix(XR, 0.05, p); } else { const u = c - 1.3; p = 1; r = 0.05; free = true; [f, y, ro] = path(u); } }
      if (i === 3) { const c = (q % 6) / 4.2; p = sm(c); wet = p; r = mix(XR, 0.6, p); f = XF + (r - XR); if (f > END + 0.12) { const u = (f - END - 0.12); f = END + 0.12 + Math.min(0.75, u * 0.8); y = -Math.min(Y - RT, u * u * 5.5); ro = -Math.min(1.57, u * 2.6); } }
      if (i === 2 || i === 3) { xr = r; xf = f; } else { xr += (r - xr) * k; xf += (f - xf) * k; } if (i === 2 && q % 4.2 < 0.05) xf = XF; fy = y; rot = ro; br.position.x = xr - PW / 2; bf.position.set(xf + PW / 2, fy, 0); bf.rotation.z = rot; rod.position.x = xr - PW;
      gh.forEach(o => { o.visible = i === 2 && free && q % 4.2 - 1.3 > o.userData.u; }); const V = Math.max(0.2, xf - xr), P = i === 2 && free ? 1 : (XF - XR) / V; air.visible = i !== 3; if (air.visible) { const out = i === 2 && free ? (q % 4.2) - 1.3 : 0; A.forEach((o, j) => { const w = o.a + t * 0.5 * o.v, rr = o.r * (0.85 + 0.15 * Math.sin(t * 2 * o.v + o.k)); let x = xr + 0.08 + (Math.min(xf, i === 2 && free ? END : 99) - xr - 0.16) * cl(o.u + 0.03 * Math.sin(t * 3 * o.v + o.k)), yy = Math.cos(w) * rr, zz = Math.sin(w) * rr, z = 1; if (out > 0 && j % 2) { const g = Math.max(0, out - (1 - o.u) * 0.35); x += g * 2.6; const sp = Math.max(0, x - END); yy *= 1 + sp * 0.45; zz *= 1 + sp * 0.45; z = Math.max(0.0001, 1 - sp / 3.4); } M.makeScale(z, z, z); M.setPosition(x, yy, zz); air.setMatrixAt(j, M); }); air.instanceMatrix.needsUpdate = true; }
      wat.visible = i === 3; const we = Math.min(END, f); if (i === 3) { const e = y < -0.02 || f > END ? END : xf, L = Math.max(0.05, e - xr); wat.scale.y = L; wat.position.x = xr + L / 2; } const pour = i === 3 && xf >= END - 0.02 && q % 6 < 4.6; drop.visible = pud.visible = i === 3 && wet > 0.22; if (drop.visible) { Dp.forEach((o, j) => { const u = (o.u + t * 1.1) % 1, x = END + u * o.v * 1.9, yy = o.y * (1 - u * 0.5) - 1.9 * u * u * 1.15 + 0.05, z = pour && Y + yy > 0.02 ? 1 : 0.0001; M.makeScale(z, z, z); M.setPosition(x, yy, o.z * (1 - u * 0.3)); drop.setMatrixAt(j, M); }); drop.instanceMatrix.needsUpdate = true; const z = 0.3 + 1.0 * cl((wet - 0.22) * 1.5); pud.scale.set(z, 1, z * 0.8); }
      const pr = i === 0 ? 0 : i === 1 ? 1 : q % (i === 2 ? 4.2 : 6) < (i === 2 ? 1.3 : 4.2) ? 1 : 0; push.visible = !!pr; push.set([xr - PW - 4.45, 0, 0], [xr - PW - 3.35, 0, 0]);
      const show = (i === 1 || (i === 2 && !free)) && P > 1.05, len = 0.16 + 0.62 * (P - 1); [...fr, ...bk].forEach((a, j) => { a.visible = show; if (!show) return; const yy = [-0.3, 0, 0.3][j % 3]; if (j < 3) a.set([xf - 0.1 - len, yy, 0.3], [xf - 0.02, yy, 0.3]); else a.set([xr + 0.1 + len, yy, 0.3], [xr + 0.02, yy, 0.3]); });
      la.show = i < 2; la.at((xr + xf) / 2, Y + 0.68, 0); la.set(i ? 'ちぢんだ空気' : 'とじこめた空気'); lf.show = i !== 1 && !(i === 3 && f > END); lf.at(xf + 0.2, Y + fy - (i ? 1.25 : 1.2), 0.3); lr.show = i === 0; lr.at(xr - 0.2, Y - 1.2, 0.3); lp.show = !!pr; lp.at(xr - PW - 3.9, Y + 0.25, 0); lk.show = i === 1 && show; lk.at((xr + xf) / 2, Y - 1.25, 0.5); lg.show = i === 2 && free; lw.show = i === 3; lw.at((xr + we) / 2, Y + 0.72, 0);
    };
  },
});
