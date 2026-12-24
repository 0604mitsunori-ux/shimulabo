// 太陽光発電：解説の3D図解（①かたむきと季節 ②屋根の向きと1日の太陽の動き）
import { THREE, figure, add, mat, ground } from '../../assets/three/fig3d.js';
import { sunBall, tree, person } from '../../assets/three/kit3d.js';
const D2R = Math.PI / 180, cl = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x)), V = (x, y, z = 0) => new THREE.Vector3(x, y, z);
const LAT = 35.7, DEC = [23.4, 0, -23.4];                                              // 東京の緯度と、夏至・春分秋分・冬至の太陽の位置
// パネルの絵（青い板に細い線）
const cells = (nx, ny) => { const c = document.createElement('canvas'); c.width = nx * 48; c.height = ny * 48; const g = c.getContext('2d'); g.fillStyle = '#c9d6de'; g.fillRect(0, 0, c.width, c.height); for (let i = 0; i < nx; i++) for (let j = 0; j < ny; j++) { g.fillStyle = '#1c3f78'; g.fillRect(i * 48 + 3, j * 48 + 3, 42, 42); g.fillStyle = 'rgba(160,200,240,.35)'; g.fillRect(i * 48 + 17, j * 48 + 3, 1.5, 42); g.fillRect(i * 48 + 31, j * 48 + 3, 1.5, 42); } const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t; };

// ① 正午ごろの太陽とパネルのかたむき（左が南）
figure('fig3d-1', {
  bg: 0xcfe6f2, size: 6, fov: 30, hemi: 1.5, sunI: 0, swing: 0.08, phMin: 0, cam: { tgt: [-0.5, 2.25, 0], dist: 12.6, th: 0.3, ph: 0.16 }, auto: 7,
  steps: [
    { b: '夏至', note: '夏は、太陽が高い所にあります。パネルを平らに近くすると、光にまっすぐ向きます。' },
    { b: '春分・秋分', note: '春と秋は、太陽の高さが中くらい。ななめに立てると、光にまっすぐ向きます。' },
    { b: '冬至', note: '冬は、太陽が低い所にあります。パネルを大きく立てたほうが、光をたくさん受けられます。' },
  ],
  ctl: [{ id: 'b', label: 'パネルのかたむき', min: 0, max: 90, step: 5, val: 30, fmt: v => v === 0 ? '0度（平ら）' : v === 90 ? '90度（かべ）' : v + '度' }],
  build(s) {
    ground(s, { r: 4.6, color: 0xb9d3a0, edge: 0x9a8465 });
    const key = new THREE.DirectionalLight(0xfff1d0, 2.6); key.castShadow = true; const c = key.shadow.camera; c.left = c.bottom = -5; c.right = c.top = 5; c.near = 0.1; c.far = 30; key.shadow.mapSize.set(1024, 1024); key.shadow.bias = -0.0008; key.shadow.normalBias = 0.03; s.scene.add(key, key.target);
    const sun = sunBall({ r: 0.42 }); s.scene.add(sun);
    const P = V(0.5, 1.55), HL = 1.35, WZ = 2.7, pv = new THREE.Group(); pv.position.copy(P); s.scene.add(pv);
    const face = mat(0xffffff, { map: cells(6, 6), roughness: 0.35, emissive: 0xffc861, emissiveIntensity: 0 }), fr = mat(0xdfe5e9, { roughness: 0.5 }); add(s, new THREE.BoxGeometry(HL * 2, 0.09, WZ), [fr, fr, face, fr, fr, fr], [0, 0, 0], pv);
    add(s, new THREE.CylinderGeometry(0.075, 0.09, P.y, 16), fr, [P.x, P.y / 2 - 0.03, 0]); add(s, new THREE.CylinderGeometry(0.3, 0.36, 0.12, 24), mat(0xaab4ba), [P.x, 0.06, 0]);
    const t1 = tree({ h: 1.7 }); t1.position.set(2.9, 0, -2.2); s.scene.add(t1); const t2 = tree({ h: 1.25 }); t2.position.set(3.6, 0, -1.1); s.scene.add(t2); const man = person({ h: 1.35, shirt: 0xe07a5f }); man.position.set(2.7, 0, 1.4); man.rotation.y = -1.1; s.scene.add(man);
    // 太陽の光：等しい間かくの筋。パネルに当たった筋だけ濃い黄色
    const NS = 13, ZS = [-1.05, -0.35, 0.35, 1.05], nr = NS * ZS.length, hit = new THREE.MeshBasicMaterial({ color: 0xffb400, transparent: true, opacity: 0.95, toneMapped: false }), miss = new THREE.MeshBasicMaterial({ color: 0xffffff, transparent: true, opacity: 0.42, toneMapped: false, depthWrite: false }), cg = new THREE.CylinderGeometry(0.018, 0.018, 1, 6);
    const rays = []; for (let i = 0; i < NS; i++) for (const z of ZS) { const m = new THREE.Mesh(cg, miss); s.scene.add(m); rays.push({ m, i, z }); }
    const dots = new THREE.InstancedMesh(new THREE.SphereGeometry(0.052, 10, 8), new THREE.MeshBasicMaterial({ color: 0xffa400, toneMapped: false }), nr * 3), M = new THREE.Matrix4(); dots.frustumCulled = false; s.scene.add(dots);
    const lp = s.label('', [P.x + 0.4, 3.35, 0], { acc: true }), lh = s.label('', [-3.4, 0.35, 0.6], {}); s.label('南', [-4.1, -0.45, 1.2], { dk: true }); s.label('北', [4.1, -0.45, 1.2], { dk: true });
    let h = 77.7, b = 30; const d = V(0, 0), p = V(0, 0), q = V(0, 0), up = V(0, 1, 0), end = [];
    return (t, dt) => {
      const k = Math.min(1, dt * 3.2 + (dt ? 0 : 1)), H = 90 - LAT + DEC[s.step]; h += (H - h) * k; b += (s.v.b - b) * k; const a = h * D2R, be = b * D2R; d.set(-Math.cos(a), Math.sin(a), 0); p.set(Math.sin(a), Math.cos(a), 0);
      pv.rotation.z = be; const c1 = Math.max(0, Math.sin(a + be)); sun.position.set(P.x + d.x * 4.6 - 0.2, P.y + d.y * 3.1 + 0.2, -0.8); key.position.copy(P).addScaledVector(d, 12); key.target.position.copy(P);
      face.emissiveIntensity = 0.05 + 0.42 * c1 * c1;
      rays.forEach((o, i) => { const sf = (o.i - (NS - 1) / 2) * 0.26, si = Math.sin(a + be), at = si > 0.02 ? sf / si : 99, on = Math.abs(at) < HL; q.copy(P).addScaledVector(p, sf); let e; if (on) e = V(P.x + at * Math.cos(be), P.y + at * Math.sin(be) + 0.05, o.z); else { const g = -q.y / d.y; e = V(q.x + d.x * g, 0, o.z); if (Math.hypot(e.x, e.z) > 4.5) { const g2 = (-0.05 - q.y) / d.y; e = V(q.x + d.x * g2, -0.05, o.z); } } const st = V(q.x, q.y, o.z).addScaledVector(d, 3 - 0.0 * i), L = st.distanceTo(e); o.m.position.copy(st).lerp(e, 0.5); o.m.scale.set(1, L, 1); o.m.quaternion.setFromUnitVectors(up, st.clone().sub(e).normalize()); o.m.material = on ? hit : miss; o.m.visible = on || o.i % 2 === 0; end[i] = { st, e, on }; });
      let n = 0; for (let i = 0; i < nr; i++) for (let j = 0; j < 3; j++) { const o = end[i], u = (j / 3 + t * 0.32 + i * 0.137) % 1, z = o.on ? 1 : 0.0001; M.makeScale(z, z, z); q.copy(o.st).lerp(o.e, u); M.setPosition(q); dots.setMatrixAt(n++, M); } dots.instanceMatrix.needsUpdate = true;
      lp.set('受ける光 ' + Math.round(Math.max(0, Math.sin((H + s.v.b) * D2R)) * 100) + '%'); lh.set('太陽の高さ 約' + Math.round(H) + '度');
    };
  },
});

// ② 春分・秋分の1日。太陽は東→南→西。4つの向きの屋根（かたむき30度）が受ける光をくらべる。見ている人は南にいて、右が東・左が西
const FACE = [['西向き', 90, 0x7a6bc0], ['南向き', 0, 0xe2574c], ['北向き', 180, 0x6b7c85], ['東向き', -90, 0x3f8fd8]];           // 方位角（南＝0、東＝−90、西＝＋90）
const sunAt = hr => { const w = (hr - 12) * 15 * D2R, L = LAT * D2R; return { e: Math.cos(w) * Math.cos(L), w: Math.sin(w), s: Math.cos(w) * Math.sin(L) }; };   // 赤緯0度のとき（上・西・南の成分）
const got = (az, hr, tilt = 30) => { const o = sunAt(hr); if (o.e <= 0) return 0; const a = az * D2R, T = tilt * D2R; return Math.max(0, Math.cos(T) * o.e + Math.sin(T) * (o.s * Math.cos(a) + o.w * Math.sin(a))); };
const cum = FACE.map(f => { const r = [0]; for (let i = 0; i < 144; i++) r.push(r[i] + got(f[1], 6 + (i + 0.5) / 12)); return r; }), MAXC = cum[1][144];
figure('fig3d-2', {
  bg: 0xcfe4ee, size: 7, fov: 30, hemi: 1.35, sunI: 0, swing: 0.05, phMin: 0.05, cam: { tgt: [0, 1.95, 0], dist: 13, th: 0.1, ph: 0.3 },
  ctl: [{ id: 'h', label: '時こく', min: 6, max: 18, step: 0.5, val: 14, fmt: v => Math.floor(v) + '時' + (v % 1 ? '30分' : '') }],
  build(s) {
    ground(s, { r: 5, color: 0xbfd6a6, edge: 0x9a8465 });
    const key = new THREE.DirectionalLight(0xfff1d0, 2.6); key.castShadow = true; const c = key.shadow.camera; c.left = c.bottom = -6; c.right = c.top = 6; c.near = 0.1; c.far = 30; key.shadow.mapSize.set(1024, 1024); key.shadow.bias = -0.0008; key.shadow.normalBias = 0.03; s.scene.add(key, key.target);
    // 片がわだけ屋根のある家。低い方が、屋根の向いている方
    const D = 0.62, h1 = 0.55, h2 = h1 + 2 * D * Math.tan(30 * D2R), sh = new THREE.Shape([[-D, 0], [D, 0], [D, h1], [-D, h2]].map(q => new THREE.Vector2(...q))), wg = new THREE.ExtrudeGeometry(sh, { depth: 1.24, bevelEnabled: false }); wg.translate(0, 0, -0.62); wg.rotateY(-Math.PI / 2);   // +z が低い方
    const map = cells(4, 5), X = i => -3.3 + i * 2.2, Z = 0.75, pan = [], beams = [], bars = [], lb = [], bm = c => new THREE.MeshBasicMaterial({ color: 0xffb52e, transparent: true, opacity: 0, depthWrite: false, toneMapped: false });
    FACE.forEach((f, i) => {
      const g = new THREE.Group(); g.position.set(X(i), 0, Z); g.rotation.y = -f[1] * D2R; s.scene.add(g); add(s, wg, mat(0xf3ead9), [0, 0, 0], g);
      const face = mat(0xffffff, { map, roughness: 0.4, emissive: 0xffb63a, emissiveIntensity: 0 }), fr = mat(0xdfe5e9); const q = add(s, new THREE.BoxGeometry(1.36, 0.08, 1.62), [fr, fr, face, fr, fr, fr], [0, (h1 + h2) / 2 + 0.06, 0], g); q.rotation.x = 30 * D2R; pan.push(face);
      const b = new THREE.Mesh(new THREE.CylinderGeometry(0.42, 0.1, 1, 20, 1, true), bm()); s.scene.add(b); beams.push(b);
      bars.push(add(s, new THREE.BoxGeometry(0.95, 1, 0.5), mat(f[2], { roughness: 0.45, emissive: f[2], emissiveIntensity: 0.35 }), [X(i), 0, -1.55])); lb.push(s.label(f[0], [X(i), 0, -1.55], { pri: 2 }));
    });
    const RX = 4.9, pos = hr => { const o = sunAt(hr); return V(-o.w * RX, o.e * 5.6, o.s * 2.2); }, pts = []; for (let i = 0; i <= 60; i++) pts.push(pos(6 + i / 5)); s.scene.add(new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 90, 0.02, 8), new THREE.MeshBasicMaterial({ color: 0xf2a93b, toneMapped: false }))); const sun = sunBall({ r: 0.34 }); s.scene.add(sun);
    s.label('東', [4.75, 0.1, 0.9], { dk: true }); s.label('西', [-4.75, 0.1, 0.9], { dk: true }); s.label('南（手前）', [0, -0.55, 4.6], { dk: true }); const up = V(0, 1, 0), roof = V(0, 0), d = V(0, 0); let h = 14;
    return (t, dt) => {
      h += (s.v.h - h) * Math.min(1, dt * 4 + (dt ? 0 : 1)); const S = pos(h); sun.position.copy(S); const o = sunAt(h); d.set(-o.w, Math.max(0.02, o.e), o.s).normalize(); key.position.copy(d).multiplyScalar(14); key.intensity = 2.8 * cl(o.e / 0.2); s.hemi.intensity = 0.95 + 0.45 * cl(o.e / 0.5);
      FACE.forEach((f, i) => { const g = got(f[1], h), u = cl((h - 6) * 12, 0, 143.99), j = Math.floor(u), v = cum[i][j] + (cum[i][j + 1] - cum[i][j]) * (u - j), y = Math.max(0.03, v / MAXC * 3.1); pan[i].emissiveIntensity = 0.8 * Math.pow(g, 1.5); bars[i].scale.y = y; bars[i].position.y = y / 2; lb[i].at(X(i), y + 0.02, -1.55);
        roof.set(X(i), (h1 + h2) / 2 + 0.1, Z); const L = roof.distanceTo(S); beams[i].position.copy(roof).lerp(S, 0.5); beams[i].scale.set(1, L, 1); beams[i].quaternion.setFromUnitVectors(up, roof.clone().sub(S).normalize()); beams[i].material.opacity = 0.42 * g * g * (0.88 + 0.12 * Math.sin(t * 3 + i)); beams[i].visible = g > 0.03; });
    };
  },
});
