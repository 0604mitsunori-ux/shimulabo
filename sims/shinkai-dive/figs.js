// 深海：解説の3D図解（①光が届くのは上のうすい所だけ・本当の割合 ②風船はちぢみ、魚の体はつぶれない）
import { THREE, figure, add, mat } from '../../assets/three/fig3d.js';
import { arrow } from '../../assets/three/anim3d.js';
import { sunBall } from '../../assets/three/kit3d.js';
const R = Math.random, cl = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x)), V = (x, y, z = 0) => new THREE.Vector3(x, y, z);

// ① 500m＝1 の同じ縮尺。海の平均の深さ 3,700m までを切り出す
figure('fig3d-1', {
  bg: 0xbcdcea, size: 9, fov: 30, hemi: 1.3, sunI: 1.6, swing: 0.1, phMin: 0, shadows: false, auto: 7, cam: { tgt: [1.5, -3.2, 0], dist: 18, th: 0.5, ph: 0.2 },
  steps: [
    { b: '全体', note: '海の平均の深さ（約3,700m）まで切り出した形です。明るいのは、いちばん上のうすい所だけ。', cam: { tgt: [1.5, -3.2, 0], dist: 18, th: 0.5, ph: 0.2 } },
    { b: '200mまで', note: '水深200mで、光は水面の約1%になります。植物プランクトンが光合成できるのは、だいたいここまでです。', cam: { tgt: [0.2, -0.5, 0.4], dist: 7.4, th: 0.5, ph: 0.2 } },
    { b: '1,000mより下', note: '1,000mより深い所には、太陽の光がほとんど届きません。ここから海の底まで、まっ暗な世界が続きます。自分で光る生き物がいます。', cam: { tgt: [0.2, -4.6, 0.4], dist: 12, th: 0.4, ph: 0.06 } },
  ],
  build(s) {
    const W = 6.4, Dp = 4, H = 7.4, y = m => -m / 500, lit = m => Math.pow(0.01, m / 200);                 // 200mで1%（ページの計算と同じ減り方）
    // 海の側面：深さごとの明るさ。まっ暗でも形が分かるように、いちばん下は濃い紺にする
    const cv = document.createElement('canvas'); cv.width = 4; cv.height = 1024; const c = cv.getContext('2d'), a = [84, 196, 226], b = [4, 12, 26], md = [14, 58, 96]; for (let i = 0; i < 1024; i++) { const m = i / 1024 * 3700, k = Math.pow(lit(m), 0.28), q = cl(1 - m / 1000); const f = b.map((v, j) => Math.round(v + (md[j] - v) * q * 0.75 + (a[j] - v) * k * 0.95)); c.fillStyle = 'rgb(' + f.map(v => Math.min(255, v)).join(',') + ')'; c.fillRect(0, i, 4, 1); }
    const tx = new THREE.CanvasTexture(cv); tx.colorSpace = THREE.SRGBColorSpace; const side = new THREE.MeshBasicMaterial({ map: tx, toneMapped: false }), top = mat(0x7fd6ec, { roughness: 0.25, emissive: 0x2a93b8, emissiveIntensity: 0.5 }), bot = mat(0x4a4038, { roughness: 1 });
    // 手前と右の面を切って、中が見えるくぼみにする（奥の壁・左の壁・底・手前の側面）
    const g = new THREE.Mesh(new THREE.BoxGeometry(W, H, Dp), [side, side, top, bot, side, side]); g.position.y = -H / 2; s.scene.add(g);
    const sf = new THREE.PlaneGeometry(W, Dp, 40, 24); sf.rotateX(-Math.PI / 2); const sm = new THREE.Mesh(sf, top); sm.position.y = 0.07; s.scene.add(sm); const p0 = sf.attributes.position;
    const bed = add(s, new THREE.BoxGeometry(W, 0.34, Dp), mat(0x6b5b4a, { roughness: 1 }), [0, -H - 0.17, 0]); bed.castShadow = false;
    const sun = sunBall({ r: 0.45 }); sun.position.set(-1.9, 2.1, -1.2); s.scene.add(sun);
    // 光の筋（手前の面の前を、深さで弱くなりながらおりる）
    const rg = new THREE.PlaneGeometry(0.5, 2, 6, 40), rays = []; { const n = rg.attributes.position.count, co = new Float32Array(n * 3); for (let i = 0; i < n; i++) { const m = (1 - rg.attributes.position.getY(i)) * 500, k = Math.pow(lit(m), 0.45) * Math.pow(Math.cos(rg.attributes.position.getX(i) / 0.25 * Math.PI / 2), 2); co.set([0.9 * k, 0.95 * k, 0.62 * k], i * 3); } rg.setAttribute('color', new THREE.BufferAttribute(co, 3)); }
    for (let i = 0; i < 9; i++) { const m = new THREE.Mesh(rg, new THREE.MeshBasicMaterial({ vertexColors: true, transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, side: THREE.DoubleSide, toneMapped: false, opacity: 0.5 })); m.position.set(-2.8 + i * 0.7, -1, Dp / 2 + 0.02 + (i % 3) * 0.012); rays.push(m); s.scene.add(m); }
    const ln = (m, col) => { const y0 = y(m); for (const [w, x, z, ry] of [[W + 0.06, 0, Dp / 2 + 0.03, 0], [Dp + 0.06, W / 2 + 0.03, 0, Math.PI / 2]]) { const q = new THREE.Mesh(new THREE.BoxGeometry(w, 0.022, 0.02), new THREE.MeshBasicMaterial({ color: col, toneMapped: false })); q.position.set(x, y0, z); q.rotation.y = ry; s.scene.add(q); } }; ln(200, 0xffe08a); ln(1000, 0x7fb4e6);
    // 自分で光る生き物（位置はイメージ）
    const n = 70, gl = new THREE.InstancedMesh(new THREE.SphereGeometry(0.035, 10, 8), new THREE.MeshBasicMaterial({ color: 0x7ff0ff, toneMapped: false, transparent: true, opacity: 0.95 }), n), M = new THREE.Matrix4(), G = Array.from({ length: n }, (_, i) => { const f = i % 3; return { x: f ? (R() - 0.5) * (W - 0.4) : W / 2 + 0.05, y: y(1050 + R() * 2500), z: f ? Dp / 2 + 0.05 : (R() - 0.5) * (Dp - 0.4), k: R() * 6.3, w: 0.5 + R() }; }); gl.frustumCulled = false; s.scene.add(gl);
    s.label('海面', [-2.6, 0.12, 2], {}); const l2 = s.label('200m 光は約1%', [4.55, y(200) - 0.12, 1.2], { acc: true }), l1 = s.label('1,000m ほぼ届かない', [4.9, y(1000) - 0.35, 1.2], { dk: true, pri: 2 }), l3 = s.label('3,700m 平均の深さ', [4.7, y(3700) - 0.2, 1.2], { dk: true }), lg = s.label('自分で光る生き物', [0.2, y(2300), 2.1], { dk: true });
    return (t) => {
      for (let i = 0; i < p0.count; i++) p0.setY(i, Math.sin(p0.getX(i) * 2.2 + t * 1.6) * 0.025 + Math.sin(p0.getZ(i) * 3 - t * 1.2) * 0.02); p0.needsUpdate = true; sf.computeVertexNormals();
      rays.forEach((m, i) => { m.material.opacity = 0.34 + 0.2 * Math.sin(t * 1.1 + i * 1.7); m.position.x = -2.8 + i * 0.7 + Math.sin(t * 0.4 + i) * 0.12; });
      G.forEach((o, i) => { const z = 0.4 + 1.1 * Math.pow(Math.max(0, Math.sin(t * o.w + o.k)), 2); M.makeScale(z, z, z); M.setPosition(o.x + Math.sin(t * 0.3 + o.k) * 0.08 * (o.x > 3.2 ? 0 : 1), o.y, o.z); gl.setMatrixAt(i, M); }); gl.instanceMatrix.needsUpdate = true;
      const i = s.step; l3.show = i !== 1; lg.show = i === 2; l2.show = i !== 2; l1.show = i !== 1; const w = i ? 0.9 : 4.6; l2.at(i ? 0.9 : 4.55, y(200) - (i ? 0.3 : 0.12), i ? 2.1 : 1.2); l1.at(w, y(1000) - (i ? 0.52 : 0.35), i ? 2.1 : 1.2); l3.at(w, y(3700) - (i ? -0.05 : 0.2), i ? 2.1 : 1.2);
    };
  },
});

// ② 深さを変えて、風船（空気）と魚（水が多い体）をくらべる
const DEP = [0, 10, 20, 30, 50, 100, 200, 500, 1000];
figure('fig3d-2', {
  bg: 0x3f9fc4, size: 6, fov: 30, hemi: 1.7, sunI: 2.2, swing: 0.1, phMin: -0.1, cam: { tgt: [0.1, 0, 0], dist: 10.2, th: 0.2, ph: 0.12 },
  ctl: [{ id: 'd', label: '水の深さ', min: 0, max: 8, step: 1, val: 1, fmt: v => DEP[v].toLocaleString() + 'm' }],
  build(s) {
    const X = -2.05, F = 1.75, rub = mat(0xe8596a, { roughness: 0.3, transparent: true, opacity: 0.62, side: THREE.DoubleSide, depthWrite: false });
    const bal = new THREE.Group(); bal.position.set(X, 0, 0); s.scene.add(bal); const bs = add(s, new THREE.SphereGeometry(1, 48, 32), rub, [0, 0, 0], bal); bs.scale.y = 1.08; bs.receiveShadow = false; const kn = add(s, new THREE.ConeGeometry(0.1, 0.16, 16), mat(0xc83e50), [0, -1.14, 0], bal);
    const gh = new THREE.Mesh(new THREE.SphereGeometry(1, 40, 28), new THREE.MeshStandardMaterial({ color: 0xffffff, transparent: true, opacity: 0.2, depthWrite: false, roughness: 0.2 })); gh.position.set(X, 0, 0); gh.scale.y = 1.08; s.scene.add(gh);
    const na = 46, air = new THREE.InstancedMesh(new THREE.SphereGeometry(0.045, 10, 8), mat(0xffffff, { emissive: 0x88a6b8, emissiveIntensity: 0.4 }), na), M = new THREE.Matrix4(), A = Array.from({ length: na }, () => ({ d: V(R() - 0.5, R() - 0.5, R() - 0.5).normalize().multiplyScalar(Math.cbrt(R()) * 0.86), k: R() * 6.3 })); air.frustumCulled = false; s.scene.add(air);
    // 魚（模式）
    const fish = new THREE.Group(); fish.position.set(F, 0, 0); s.scene.add(fish); const bm = mat(0x5b7f9c, { roughness: 0.45 }), pf = []; for (let i = 0; i <= 26; i++) { const u = i / 26; pf.push(new THREE.Vector2(Math.max(0.001, 0.62 * Math.pow(Math.sin(Math.PI * Math.pow(u, 0.72)), 0.85) + 0.07 * u), (u - 0.45) * 2.5)); }
    const bd = add(s, new THREE.LatheGeometry(pf, 40), bm, [0, 0, 0], fish); bd.rotation.z = -Math.PI / 2; bd.rotation.y = 0; bd.scale.set(1, 1, 0.62); const be = add(s, new THREE.LatheGeometry(pf, 40), mat(0xdfe8ee, { roughness: 0.5 }), [0.03, -0.06, 0], fish); be.rotation.z = -Math.PI / 2; be.scale.set(0.93, 0.93, 0.56);
    const fin = (pts, x, y, z, rx = 0) => { const sh = new THREE.Shape(pts.map(q => new THREE.Vector2(...q))), m = add(s, new THREE.ExtrudeGeometry(sh, { depth: 0.05, bevelEnabled: true, bevelSize: 0.03, bevelThickness: 0.02, bevelSegments: 2 }), mat(0x3f6480, { roughness: 0.6, side: THREE.DoubleSide }), [x, y, z], fish); m.rotation.x = rx; return m; };
    const tail = new THREE.Group(); tail.position.set(1.3, 0, 0); fish.add(tail); const tf = fin([[0, -0.06], [0.62, -0.58], [0.45, 0], [0.62, 0.58], [0, 0.06]], 0, 0, -0.03); tail.add(tf); fin([[-0.35, 0], [0.1, 0.42], [0.55, 0.36], [0.5, 0]], 0, 0.52, -0.03); fin([[0, 0], [0.42, -0.3], [0.5, -0.04]], -0.25, -0.2, 0.36, 0.5); for (const z of [-1, 1]) { add(s, new THREE.SphereGeometry(0.115, 20, 14), mat(0xffffff, { roughness: 0.2 }), [-0.74, 0.12, z * 0.27], fish); add(s, new THREE.SphereGeometry(0.07, 16, 12), mat(0x101820, { roughness: 0.1 }), [-0.78, 0.12, z * 0.34], fish); }
    // 水がおす力（赤）と、魚の体の中からおし返す力（青）
    const dirs = []; for (let i = 0; i < 10; i++) { const a = i / 10 * 6.283 + 0.2; dirs.push(V(Math.cos(a), Math.sin(a), i % 2 ? 0.35 : -0.35).normalize()); } 
    const ar = (c, r) => { const a = arrow(c, r); s.scene.add(a); return a; }, a1 = dirs.map((e, i) => { const a = i / 7 * 6.283 + 0.35; if (i < 7) e.b = V(Math.cos(a), Math.sin(a), 0.12).normalize(); const o = ar(0xffb02e, 0.05); o.visible = i < 7; return o; }), a2 = dirs.slice(0, 10).map(() => ar(0xffb02e, 0.05)), a3 = dirs.slice(0, 10).map(() => ar(0xffffff, 0.04));
    const bub = new THREE.InstancedMesh(new THREE.SphereGeometry(0.03, 8, 6), new THREE.MeshBasicMaterial({ color: 0xffffff, transparent: true, opacity: 0.35 }), 60), Bb = Array.from({ length: 60 }, () => [(R() - 0.5) * 13, R() * 8, -1.5 - R() * 5, 0.5 + R()]); bub.frustumCulled = false; s.scene.add(bub);
    const lp = s.label('', [0, 2.4, 0], { acc: true }), lb = s.label('', [X, -2.15, 0], { pri: 2 }), lf = s.label('大きさは同じ', [F, -2.15, 0], { pri: 2 }); s.label('風船（空気）', [X, 1.7, 0], { dk: true }); s.label('魚（空気がほとんどない）', [F, 1.85, 0], { dk: true });
    const C0 = new THREE.Color(0x3f9fc4), C1 = new THREE.Color(0x061427), p = V(0, 0), q = V(0, 0); let v = 1, r = 0.79;
    return (t, dt) => {
      const k = Math.min(1, dt * 4 + (dt ? 0 : 1)); v += (s.v.d - v) * k; const i0 = Math.min(7, Math.floor(v)), d = DEP[i0] + (DEP[i0 + 1] - DEP[i0]) * (v - i0), P = 1 + d / 10; r = Math.cbrt(1 / P);          // 体積は気圧に反比例（ボイルの法則）
      s.scene.background.copy(C0).lerp(C1, cl(Math.pow(d / 1000, 0.32))); s.hemi.intensity = 1.7 - 0.55 * cl(d / 500);
      bal.scale.setScalar(r); A.forEach((o, i) => { p.copy(o.d); p.x += Math.sin(t * 1.7 + o.k) * 0.09; p.y += Math.cos(t * 1.4 + o.k * 2) * 0.09; p.multiplyScalar(r).add(bal.position); const z = Math.min(1, r * 1.7); M.makeScale(z, z, z); M.setPosition(p); air.setMatrixAt(i, M); }); air.instanceMatrix.needsUpdate = true;
      const len = 0.24 + 0.3 * Math.log10(P), pu = 1 + 0.07 * Math.sin(t * 3); dirs.forEach((e, i) => { const o = r * 1.1 + 0.06; if (i < 7) { p.copy(e.b).multiplyScalar(o + len * pu).add(bal.position); q.copy(e.b).multiplyScalar(o).add(bal.position); a1[i].set(p, q); } if (i < 10) { const u = Math.atan2(e.y, e.x), ex = 1.22, ey = 0.66, rr = ex * ey / Math.hypot(ey * Math.cos(u), ex * Math.sin(u)); const n = V(Math.cos(u), Math.sin(u), 0); p.copy(n).multiplyScalar(rr + 0.12 + len * pu).add(fish.position); p.z += 0.45; q.copy(n).multiplyScalar(rr + 0.12).add(fish.position); q.z += 0.45; a2[i].set(p, q); q.copy(n).multiplyScalar(rr - 0.02).add(fish.position); q.z += 0.5; const l3 = Math.min(len, rr * 0.62); p.copy(n).multiplyScalar(rr - 0.02 - l3).add(fish.position); p.z += 0.5; a3[i].set(p, q); a3[i].visible = Math.abs(Math.cos(u)) < 0.99; } });
      fish.position.y = Math.sin(t * 1.1) * 0.05; tail.rotation.y = Math.sin(t * 3) * 0.35;
      Bb.forEach((b, i) => { const y = ((b[1] + t * 0.35 * b[3]) % 8) - 4; M.makeScale(b[3], b[3], b[3]); M.setPosition(b[0], y, b[2]); bub.setMatrixAt(i, M); }); bub.instanceMatrix.needsUpdate = true;
      const near = Math.round(s.v.d), n = 1 + DEP[near] / 10; lp.set(DEP[near].toLocaleString() + 'm：' + n + '気圧'); lb.set(near ? '体積は ' + n + '分の1' : 'もとの大きさ');
    };
  },
});
