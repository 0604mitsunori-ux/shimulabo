// モスキート音テスト：解説の3D図解。耳の奥のうずまき（蝸牛）の中の膜が、音の高さで決まった場所だけ大きくゆれる
// ゆれる場所は Greenwood(1990) の人の式 f = 165.4 × (10^(2.1x) − 0.88)（x＝奥からの割合）で計算
import { THREE, figure, mat, add } from '../../assets/three/fig3d.js';
const PI = Math.PI, lerp = (a, b, k) => a + (b - a) * k, clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), sm = (a, b, x) => { x = clamp((x - a) / (b - a)); return x * x * (3 - 2 * x); };
const place = f => 1 - Math.log10(f / 165.4 + 0.88) / 2.1;                 // 入口からの割合（0＝入口、1＝いちばん奥）
const rnd = (seed => () => (seed = (seed * 16807) % 2147483647) / 2147483647)(911);
figure('fig3d-1', {
  bg: 0x241f30, size: 6, fov: 30, hemi: 1.7, sunI: 2.4, swing: 0.1, phMin: 0,
  cam: { tgt: [-2.15, 0, 0.9], dist: 11.6, th: -0.12, ph: 0.42 }, auto: 7,
  steps: [
    { b: '耳の奥', note: '音は耳の穴→鼓膜→小さな骨と伝わり、いちばん奥の「うずまき」（蝸牛）に入ります。', cam: { tgt: [-2.15, 0, 0.9], dist: 11.6, th: -0.12, ph: 0.42 } },
    { b: '高い音', note: 'うずまきの中には、長い膜があります。高い音は、入口に近い所だけを大きくゆらします。', cam: { tgt: [-0.2, 0.05, 0.42], dist: 7.1, th: -0.22, ph: 0.74 } },
    { b: '低い音', note: '低い音は、入口を通りすぎて、うずまきの奥（中心の近く）を大きくゆらします。', cam: { tgt: [-0.2, 0.05, 0.42], dist: 7.1, th: -0.22, ph: 0.74 } },
    { b: '年をとる', note: 'ゆれを感じ取る細胞は、入口側から弱りやすい。だから、高い音から聞こえにくくなります。', cam: { tgt: [-0.3, 0.05, 0.55], dist: 6.5, th: -0.3, ph: 0.7 } },
  ],
  build(s) {
    // うずまきの道：手前の入口からまっすぐ入り、2回半まわって中心へ
    const pts = []; for (let i = 0; i < 30; i++) pts.push(new THREE.Vector3(lerp(-1.35, 0, i / 30), 0, 1.75));
    const TURN = 2.5; for (let i = 0; i <= 380; i++) { const k = i / 380, th = k * TURN * PI * 2, r = lerp(1.75, 0.26, Math.pow(k, 0.92)); pts.push(new THREE.Vector3(r * Math.sin(th), 0.75 * k * k, r * Math.cos(th))); }
    const curve = new THREE.CatmullRomCurve3(pts), M = 420, P = curve.getSpacedPoints(M), T = P.map((_, i) => P[Math.min(M, i + 1)].clone().sub(P[Math.max(0, i - 1)]).normalize()), N = T.map(t => new THREE.Vector3(-t.z, 0, t.x).normalize());
    // うすい殻（すき通らせて中の膜を見せる）
    const sh = new THREE.TubeGeometry(curve, 300, 0.3, 14, false), sp = sh.attributes.position; for (let i = 0; i <= 300; i++) { const c = curve.getPointAt(i / 300), q = lerp(1.05, 0.72, i / 300); for (let j = 0; j <= 14; j++) { const n = i * 15 + j; sp.setXYZ(n, c.x + (sp.getX(n) - c.x) * q, c.y + (sp.getY(n) - c.y) * q, c.z + (sp.getZ(n) - c.z) * q); } } sh.computeVertexNormals();
    const shell = new THREE.Mesh(sh, mat(0xe9d6c0, { transparent: true, opacity: 0.17, depthWrite: false, roughness: 0.35 })); shell.renderOrder = 4; s.scene.add(shell);
    const base = add(s, new THREE.CylinderGeometry(2.35, 2.45, 0.2, 70), 0x3a3348, [0, -0.52, 0]); base.castShadow = false;
    // 膜（入口はせまく、奥ほど広い）
    const pos = new Float32Array((M + 1) * 6), col = new Float32Array((M + 1) * 6), idx = []; for (let i = 0; i < M; i++) { const a = i * 2; idx.push(a, a + 1, a + 2, a + 1, a + 3, a + 2); }
    const geo = new THREE.BufferGeometry(); geo.setAttribute('position', new THREE.BufferAttribute(pos, 3)); geo.setAttribute('color', new THREE.BufferAttribute(col, 3)); geo.setIndex(idx);
    const mem = new THREE.Mesh(geo, new THREE.MeshStandardMaterial({ vertexColors: true, side: THREE.DoubleSide, roughness: 0.55, emissive: 0x20303a })); mem.frustumCulled = false; s.scene.add(mem);
    const c0 = new THREE.Color(0x5fb3c4), c1 = new THREE.Color(0xff8a2b), cc = new THREE.Color();
    // 感じ取る細胞（膜の上のつぶ）
    const HN = 170, hair = new THREE.InstancedMesh(new THREE.CapsuleGeometry(0.03, 0.09, 4, 8), mat(0xffffff, { roughness: 0.4 }), HN), hs = Array.from({ length: HN }, (_, i) => ({ u: (i + 0.5) / HN, r: rnd() })), m4 = new THREE.Matrix4(); hair.frustumCulled = false; s.scene.add(hair);
    const cA = new THREE.Color(0xffe9c9), cB = new THREE.Color(0xff6a1f), cD = new THREE.Color(0x6a6474); for (let i = 0; i < HN; i++) hair.setColorAt(i, cA);
    // 耳の穴・鼓膜・3つの小さな骨
    const outer = new THREE.Group(); s.scene.add(outer); const Z = 1.75, skin = mat(0xf0c39d, { side: THREE.DoubleSide, roughness: 0.6 }), bone = mat(0xf5ecd9, { roughness: 0.5 });
    const cut = new THREE.CylinderGeometry(0.6, 0.66, 2.7, 40, 1, true, PI * 0.62, PI * 1.12); cut.rotateZ(PI / 2); const can = new THREE.Mesh(cut, skin); can.position.set(-4.45, 0, Z); can.receiveShadow = true; outer.add(can);
    const e1 = new THREE.Mesh(new THREE.TorusGeometry(1.0, 0.2, 16, 50), mat(0xf0c39d)); e1.scale.set(0.8, 1.22, 1); e1.rotation.y = PI / 2; e1.position.set(-5.85, 0.1, Z); e1.castShadow = true; outer.add(e1); const lobe = add(s, new THREE.SphereGeometry(0.34, 22, 16), 0xf0c39d, [-5.85, -1.2, Z + 0.08], outer); lobe.scale.set(0.6, 1, 1);
    const drum = add(s, new THREE.CylinderGeometry(0.6, 0.6, 0.05, 40), mat(0xe9a59a, { transparent: true, opacity: 0.85 }), [-3.08, 0, Z], outer); drum.rotation.z = PI / 2 + 0.25;
    const os = new THREE.Group(); outer.add(os); const stick = (a, b, r) => { const A = new THREE.Vector3(...a), B = new THREE.Vector3(...b), d = B.clone().sub(A), o = add(s, new THREE.CapsuleGeometry(r, d.length(), 6, 14), bone, A.clone().addScaledVector(d, 0.5).toArray(), os); o.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), d.normalize()); return o; };
    stick([-3.0, -0.1, Z], [-2.72, 0.5, Z], 0.075); add(s, new THREE.SphereGeometry(0.17, 20, 14), bone, [-2.68, 0.6, Z], os); add(s, new THREE.SphereGeometry(0.16, 20, 14), bone, [-2.4, 0.58, Z], os); stick([-2.38, 0.5, Z], [-2.12, 0.02, Z], 0.065);
    stick([-2.05, 0, Z], [-1.5, 0.15, Z], 0.045); stick([-2.05, 0, Z], [-1.5, -0.15, Z], 0.045); const foot = add(s, new THREE.CylinderGeometry(0.24, 0.24, 0.07, 28), bone, [-1.44, 0, Z], os); foot.rotation.z = PI / 2;
    const WN = 9, waves = Array.from({ length: WN }, () => { const o = new THREE.Mesh(new THREE.RingGeometry(0.1, 0.5, 34), new THREE.MeshBasicMaterial({ color: 0xffd36b, transparent: true, opacity: 0.4, side: THREE.DoubleSide, depthWrite: false })); o.rotation.y = PI / 2; outer.add(o); return o; });
    const L0 = s.label('耳の穴', [-4.6, 0.75, Z]), L1 = s.label('鼓膜', [-3.1, -0.95, Z]), L2 = s.label('小さな骨', [-2.35, 0.85, Z]), L3 = s.label('うずまき（蝸牛）', [0.3, 1.0, 0], { acc: true });
    const Q0 = s.label('入口', [-1.5, 0.35, Z]), Q1 = s.label('奥', [0, 0.95, 0]), Q2 = s.label('', [0, 0, 0], { acc: true });
    const F = [1500, 15000, 200, 15000]; let u0 = place(F[0]), age = 0, amp = 0;
    return (t, dt) => {
      const k = s.step, e = Math.min(1, dt * 3), sw = s.st < 0.45; if (sw) amp += (0 - amp) * Math.min(1, dt * 9); else { u0 = place(F[k]); amp += (1 - amp) * e; } age += ((k === 3 ? 1 : 0) - age) * Math.min(1, dt * 1.6);
      const wl = lerp(0.045, 0.17, u0), wr = lerp(0.028, 0.05, u0), w = k === 2 ? 6 : 13;
      const env = u => amp * Math.exp(-(((u - u0) / (u < u0 ? wl : wr)) ** 2)), dy = u => { const d = (u0 - u); return env(u) * 0.17 * Math.sin(-w * t + u * lerp(120, 46, u0) + 4 * Math.exp(-Math.abs(d) * 20)); };
      for (let i = 0; i <= M; i++) { const u = i / M, y = dy(u), hw = lerp(0.1, 0.19, u), p = P[i], n = N[i], j = i * 6; pos[j] = p.x - n.x * hw; pos[j + 1] = p.y + y; pos[j + 2] = p.z - n.z * hw; pos[j + 3] = p.x + n.x * hw; pos[j + 4] = p.y + y; pos[j + 5] = p.z + n.z * hw; cc.copy(c0).lerp(c1, clamp(env(u) * 1.25)); for (const q of [0, 3]) { col[j + q] = cc.r; col[j + q + 1] = cc.g; col[j + q + 2] = cc.b; } }
      geo.attributes.position.needsUpdate = geo.attributes.color.needsUpdate = true; geo.computeVertexNormals();
      hs.forEach((h, i) => { const q = h.u * M, a = Math.floor(q), p = P[a], y = dy(h.u), lost = age * (h.r > sm(-0.05, 0.36, h.u) ? 1 : 0), z = lerp(1, 0.28, lost); m4.makeScale(1, z, 1); m4.setPosition(p.x, p.y + y + 0.085 * z, p.z); hair.setMatrixAt(i, m4); cc.copy(cA).lerp(cB, clamp(env(h.u) * 1.1) * (1 - lost)).lerp(cD, lost); hair.setColorAt(i, cc); }); hair.instanceMatrix.needsUpdate = hair.instanceColor.needsUpdate = true;
      const shake = 0.025 * Math.sin(t * (k === 2 ? 9 : 22)); os.position.x = shake; drum.position.x = -3.08 + shake;
      waves.forEach((o, i) => { const f = ((i / WN) + t * 0.16) % 1; o.position.set(lerp(-6.6, -3.2, f), 0, Z); o.material.opacity = 0.42 * Math.min(1, Math.min(f, 1 - f) * 7); o.visible = k === 0; });
      for (const l of [L0, L1, L2, L3]) l.show = k === 0; Q0.show = Q1.show = k > 0; const pk = P[Math.round(clamp(u0) * M)]; Q2.show = k > 0 && s.st > 0.6; Q2.set(k === 1 ? '高い音はここ' : k === 2 ? '低い音はここ' : '弱りやすい'); Q2.at(pk.x + (k === 2 ? 0.3 : 0.35), pk.y + (k === 2 ? -0.3 : -0.55), pk.z + (k === 2 ? 0.8 : s.mobile ? 0.5 : 0.15)); Q1.show = k === 1 || k === 3; 
    };
  },
});
