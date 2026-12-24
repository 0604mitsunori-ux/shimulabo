// 10億年後の地球ですごす：解説の3D図解（①太陽が明るくなるわけ ②暴走温室効果 ③月が遠ざかり1日が長くなる）
import { THREE, figure, ground, add, mat } from '../../assets/three/fig3d.js';
import { arrow } from '../../assets/three/anim3d.js';
import { thermo } from '../../assets/three/kit3d.js';
let sd = 11; const R = () => { sd = (sd * 16807) % 2147483647; return sd / 2147483647; };
const mix = (a, b, k) => a + (b - a) * k, cl = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x)), sm = x => { x = cl(x); return x * x * (3 - 2 * x); };
const glowTex = (() => { const c = document.createElement('canvas'); c.width = c.height = 128; const g = c.getContext('2d'), q = g.createRadialGradient(64, 64, 0, 64, 64, 64); q.addColorStop(0, 'rgba(255,255,255,1)'); q.addColorStop(.4, 'rgba(255,255,255,.35)'); q.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = q; g.fillRect(0, 0, 128, 128); return new THREE.CanvasTexture(c); })();
const glow = (c, s, o) => { const m = new THREE.Sprite(new THREE.SpriteMaterial({ map: glowTex, color: c, transparent: true, opacity: o, depthWrite: false, blending: THREE.AdditiveBlending, toneMapped: false })); m.scale.setScalar(s); return m; };
const M4 = new THREE.Matrix4();
const put = (im, i, x, y, z, k) => { M4.makeScale(k, k, k); M4.setPosition(x, y, z); im.setMatrixAt(i, M4); };

// ---- ① 太陽の中心 ----
figure('fig3d-1', {
  bg: 0x0b1024, size: 6, fov: 30, hemi: 1.1, swing: 0.12, auto: 7, cam: { tgt: [0, 0, 0], dist: 13.5, th: 0, ph: 0.12 },
  steps: [
    { b: '①今の中心', note: '太陽の中心では、水素（赤いつぶ）がぎゅうぎゅうにつまっています。', cam: { tgt: [0, 0, 0], dist: 13.5, th: 0.05, ph: 0.12 } },
    { b: '②4つが1つに', note: '水素4つが合体して、ヘリウム（青いつぶ）1つになります。つぶの数がへっていきます。', cam: { tgt: [0, 0, 0.6], dist: 7.2, th: 0.05, ph: 0.12 } },
    { b: '③熱くなる', note: 'つぶがへって、支える力が弱まり、中心がちぢみます。もっと熱くなるので、太陽は明るくなります。', cam: { tgt: [0, 0, 0], dist: 13.5, th: 0.05, ph: 0.12 } },
  ],
  build(s) {
    const g = new THREE.Group(); s.scene.add(g); const RS = 3, a = 0.95, st = Math.PI / 2 + a, len = Math.PI * 2 - 2 * a;
    const shell = new THREE.Mesh(new THREE.SphereGeometry(RS, 72, 48, st, len), new THREE.MeshBasicMaterial({ color: 0xffa62e, side: THREE.DoubleSide, toneMapped: false })); g.add(shell);
    { const c = document.createElement('canvas'); c.width = 512; c.height = 256; const q = c.getContext('2d'); q.fillStyle = '#ffa733'; q.fillRect(0, 0, 512, 256); for (let i = 0; i < 900; i++) { q.fillStyle = R() < .5 ? 'rgba(255,214,110,.28)' : 'rgba(224,104,20,.2)'; q.beginPath(); q.ellipse(R() * 512, R() * 256, 3 + R() * 9, 2 + R() * 6, 0, 0, 7); q.fill(); } const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; shell.material.map = t; shell.material.color.set(0xffffff); }
    // 切り口（中心ほど明るい）
    const cv = document.createElement('canvas'); cv.width = cv.height = 512; const c = cv.getContext('2d'), gr = c.createRadialGradient(256, 256, 0, 256, 256, 256); [[0, '#fff6cf'], [.42, '#ffe08a'], [.45, '#ffc04c'], [.7, '#ff9a2c'], [.72, '#f37a1c'], [1, '#d9560f']].forEach(q => gr.addColorStop(...q)); c.fillStyle = gr; c.fillRect(0, 0, 512, 512); const tx = new THREE.CanvasTexture(cv); tx.colorSpace = THREE.SRGBColorSpace;
    for (const ph of [st, st + len]) { const f = new THREE.Mesh(new THREE.CircleGeometry(RS, 64, -Math.PI / 2, Math.PI), new THREE.MeshBasicMaterial({ map: tx, side: THREE.DoubleSide, toneMapped: false })); f.rotation.y = Math.PI + ph; g.add(f); }
    const core = new THREE.Group(); g.add(core); const RC = 1.42, coreG = glow(0xffe9a8, 5.6, .5); coreG.material.depthTest = false; const halo = glow(0xffa640, 13, .5); core.add(coreG); halo.position.z = -1; g.add(halo);
    // 粒：4つで1組。後半の組ほど、あとでヘリウムになる
    const G = 30, hy = new THREE.InstancedMesh(new THREE.SphereGeometry(.13, 16, 12), mat(0xe5484d, { roughness: .35, emissive: 0x7a1010 }), G * 4), he = new THREE.InstancedMesh(new THREE.SphereGeometry(.2, 20, 14), mat(0x3f7fe0, { roughness: .3, emissive: 0x12306e }), G); hy.frustumCulled = he.frustumCulled = false; core.add(hy, he);
    const C = Array.from({ length: G }, (_, i) => { const y = 1 - (i + .5) / G * 2, q = Math.sqrt(1 - y * y), f = Math.PI / 2 + (R() * 2 - 1) * .84, r = RC * (.4 + .6 * Math.pow(R(), .45)); return { x: Math.cos(f) * q * r, y: y * r, z: Math.sin(f) * q * r + .12, o: R(), sp: R() * 6 }; }), T = [[1, 1, 1], [1, -1, -1], [-1, 1, -1], [-1, -1, 1]];
    const fl = Array.from({ length: 5 }, () => { const m = glow(0xfff3c0, 1.1, 0); core.add(m); return m; });
    // 外へ出る光
    const N = 150, ray = new THREE.InstancedMesh(new THREE.SphereGeometry(.05, 8, 6), new THREE.MeshBasicMaterial({ color: 0xffe28a, toneMapped: false }), N), D = Array.from({ length: N }, () => { const y = R() * 2 - 1, f = R() * 6.283, q = Math.sqrt(1 - y * y); return [Math.cos(f) * q, y, Math.sin(f) * q, R(), .8 + R() * .5]; }); ray.frustumCulled = false; s.scene.add(ray);
    const lH = s.label('水素', [0, 0, 0], { acc: true }), lE = s.label('ヘリウム', [0, 0, 0], { dk: true }), l3 = s.label('中心がちぢむ', [0, -1.7, 1.4], { acc: true }), l4 = s.label('光がふえる', [2.6, 3.0, 0], { dk: true }), l1 = s.label('太陽の中心（大きめに描いています）', [0, -1.75, 1.4], { dk: true });
    let k2 = 0, k3 = 0;
    return (t, dt) => {
      const f = Math.min(1, dt * 1.1); k2 += ((s.step === 0 ? 0 : s.step === 1 ? cl((s.st - .6) / 4.4) : 1) - k2) * Math.min(1, dt * 3); k3 += ((s.step === 2 ? 1 : 0) - k3) * f;
      let nf = 0; for (const m of fl) m.material.opacity = 0;
      C.forEach((c, i) => { const j = sm((k2 * 1.25 - c.o * .95) / .16) * (c.o < .8 ? 1 : 0), w = .04 * Math.sin(t * 5 + c.sp), sp = .24 * (1 - j), x = c.x + w, y = c.y + .04 * Math.cos(t * 4 + c.sp), z = c.z; T.forEach((q, n) => { const a = t * .8 + c.sp, u = q[0] * Math.cos(a) - q[2] * Math.sin(a), v = q[0] * Math.sin(a) + q[2] * Math.cos(a); put(hy, i * 4 + n, x + u * sp * .62, y + q[1] * sp * .62, z + v * sp * .62, j > .92 ? .0001 : 1); }); put(he, i, x, y, z, j > .85 ? sm((j - .85) / .15) : .0001); if (j > .05 && j < .999 && nf < 5) { const m = fl[nf++]; m.position.set(x, y, z + .1); m.material.opacity = Math.sin(Math.PI * j) * .95; m.scale.setScalar(.6 + 1.3 * j); } });
      hy.instanceMatrix.needsUpdate = he.instanceMatrix.needsUpdate = true;
      core.scale.setScalar(1 - .2 * k3); coreG.material.opacity = .05 + .4 * k3 + .03 * Math.sin(t * 6) * k3; coreG.scale.setScalar(4.2 + 2.4 * k3); halo.material.opacity = .38 + .34 * k3; halo.scale.setScalar(12 + 2.6 * k3); g.scale.setScalar(1 + .035 * k3);
      const L = 1.5 + 1.3 * k3, n = Math.round(mix(62, N, k3)); ray.count = n; for (let i = 0; i < n; i++) { const d = D[i], u = (d[3] + t * .28 * d[4]) % 1, r = 3.05 + u * L; put(ray, i, d[0] * r, d[1] * r, d[2] * r, Math.sin(Math.PI * u) * (1 + .5 * k3) + .001); } ray.instanceMatrix.needsUpdate = true;
      l1.show = s.step === 0; lH.show = s.step < 2; lE.show = s.step === 1 && k2 > .35; l3.show = s.step === 2; l4.show = s.step === 2; lH.at(-.9, 1.35, 1); lE.at(1.0, 1.35, 1);
    };
  },
});

// ---- ② 暴走温室効果 ----
figure('fig3d-2', {
  bg: 0xdcebf3, size: 7, fov: 30, swing: 0.1, auto: 8, phMin: 0.02, cam: { tgt: [0, 2.6, 0], dist: 16.5, th: 0.12, ph: 0.2 },
  steps: [
    { b: '①今', note: '入ってくる光と、外へ出ていく熱が、だいたいつりあっています。' },
    { b: '②暑くなると', note: '海の水が蒸発して、水蒸気（青いつぶ）がふえます。水蒸気は熱（赤いつぶ）を地面へもどします。' },
    { b: '③止まらない', note: '熱が出にくい→もっと暑い→もっと蒸発。これがくり返されて、止まらなくなります。' },
  ],
  build(s) {
    const { scene } = s; const base = add(s, new THREE.CylinderGeometry(4.6, 4.7, .5, 72), 0xc9a877, [0, -.95, 0]); base.castShadow = false;
    const wall = add(s, new THREE.CylinderGeometry(4.6, 4.6, 1, 72, 1, true), mat(0x8fc4e8, { transparent: true, opacity: .16, side: THREE.DoubleSide, depthWrite: false }), [0, -.2, 0]); wall.castShadow = false;
    const sea = add(s, new THREE.CylinderGeometry(4.5, 4.5, 1, 72), mat(0x2f86c9, { transparent: true, opacity: .85, roughness: .15 }), [0, -.3, 0]); sea.castShadow = false;
    const isl = add(s, new THREE.SphereGeometry(1.5, 36, 22), 0x8fae62, [1.5, -.55, .2]); isl.scale.y = .62; add(s, new THREE.SphereGeometry(1.75, 36, 22), 0xe2cd9c, [1.5, -.72, .2]).scale.y = .5;
    const th = thermo({ h: 1.7 }); th.position.set(1.5, .3, .2); scene.add(th);
    const sun = new THREE.Mesh(new THREE.SphereGeometry(.75, 32, 22), new THREE.MeshBasicMaterial({ color: 0xffb92e, toneMapped: false })); sun.position.set(-4.3, 6.1, -1); scene.add(sun); const sg = new THREE.Sprite(new THREE.SpriteMaterial({ map: glowTex, color: 0xffc44a, transparent: true, opacity: .75, depthWrite: false, toneMapped: false })); sg.scale.setScalar(3.6); sg.position.copy(sun.position); sg.position.z -= .1; scene.add(sg);
    const rays = [[-3.2, 4.9, -2.6, .25], [-2.7, 5.4, -1.2, .25]].map(p => { const a = arrow(0xf2a51a, .09); a.set([p[0], p[1], -.4], [p[2], p[3], .4]); scene.add(a); return a; });
    const TOP = 5.6, N = 90, hot = new THREE.InstancedMesh(new THREE.SphereGeometry(.09, 12, 9), new THREE.MeshBasicMaterial({ color: 0xe0402a, toneMapped: false }), N), H = Array.from({ length: N }, (_, i) => ({ x: 0, y: 0, z: 0, v: 1, w: i / N * 3.4, h: 9, up: true })); hot.frustumCulled = false; scene.add(hot);
    const V = 230, vap = new THREE.InstancedMesh(new THREE.SphereGeometry(.105, 10, 8), mat(0x7cc3ee, { roughness: .3, transparent: true, opacity: .9 }), V), W = Array.from({ length: V }, () => { const a = R() * 6.283, q = Math.sqrt(R()) * 4.1; return [Math.cos(a) * q, .7 + Math.pow(R(), .8) * 3.4, Math.sin(a) * q, R() * 6]; }); vap.frustumCulled = false; vap.castShadow = false; scene.add(vap);
    const steam = Array.from({ length: 14 }, () => { const m = new THREE.Sprite(new THREE.SpriteMaterial({ map: glowTex, color: 0xffffff, transparent: true, opacity: 0, depthWrite: false })); const a = R() * 6.283, q = 1 + R() * 3; m.userData = [Math.cos(a) * q, Math.sin(a) * q, R()]; scene.add(m); return m; });
    const upA = arrow(0xd6352b, .11), dnA = arrow(0xd6352b, .11); scene.add(upA, dnA);
    s.label('太陽の光', [-3.0, 6.5, -1], { acc: true }); const l1 = s.label('外へ出る熱', [3.3, 5.9, 0]), l2 = s.label('水蒸気', [-4.5, 2.3, 1.5], { dk: true }), l3 = s.label('もどる熱', [4.6, 2.9, 0]), l4 = s.label('海がへる', [-3.1, -1.2, 3], { acc: true });
    let q = 0; const F = [.1, .5, 1], P = [.12, .55, .93];
    return (t, dt) => {
      q += (F[s.step] - q) * Math.min(1, dt * .8); const block = q < .5 ? mix(P[0], P[1], (q - .1) / .4) : mix(P[1], P[2], (q - .5) / .5), lev = 1 - .62 * cl((q - .45) / .55);
      sea.scale.y = lev; sea.position.y = -.7 + lev * .5; th.userData.set(mix(.18, 1.0, cl((q - .1) / .9)));
      const n = Math.round(mix(16, V, q)); vap.count = n; for (let i = 0; i < n; i++) { const w = W[i]; put(vap, i, w[0] + Math.sin(t * .7 + w[3]) * .2, w[1] + Math.sin(t * .9 + w[3] * 2) * .16, w[2] + Math.cos(t * .6 + w[3]) * .2, 1); } vap.instanceMatrix.needsUpdate = true;
      H.forEach((h, i) => { if (h.w > 0) { h.w -= dt; put(hot, i, 0, -9, 0, .0001); if (h.w <= 0) { const a = R() * 6.283, r = Math.sqrt(R()) * 3.9; h.x = Math.cos(a) * r; h.z = Math.sin(a) * r; h.y = .1; h.up = true; h.v = 1.5 + R() * .6; h.h = R() < block ? 1 + R() * 2.7 : 9; } return; } h.y += dt * h.v * (h.up ? 1 : -1); if (h.up && h.y > h.h) h.up = false; if (h.y > TOP + .3 || (!h.up && h.y < .1)) h.w = .05 + R() * .4; put(hot, i, h.x + Math.sin(h.y * 5) * .1, h.y, h.z, h.y > TOP - .5 ? cl((TOP + .3 - h.y) / .8, .01, 1) : 1); }); hot.instanceMatrix.needsUpdate = true;
      for (const m of steam) { const d = m.userData, u = (d[2] + t * .14) % 1; m.position.set(d[0], .1 + u * 2.4, d[1]); m.scale.setScalar(.8 + u * 1.7); m.material.opacity = Math.sin(Math.PI * u) * .55 * cl(q * 1.3 - .1); }
      rays.forEach((a, i) => a.grow(.65 + .35 * Math.sin(t * 2.2 - i * .6))); const pu = .5 + .5 * Math.sin(t * 2.4); const e = 1 - block; upA.set([3.3, 3.6, 0], [3.3, 3.6 + .5 + 1.7 * e, 0]); upA.scale.setScalar(1); upA.grow(.85 + .15 * pu); dnA.set([4.5, 2.5, 0], [4.5, 2.5 - .4 - 1.6 * block, 0]); dnA.grow(block > .25 ? .85 + .15 * pu : 0);
      l3.show = block > .3; l2.show = true; l4.show = s.step === 2 && lev < .75; l1.set(s.step === 2 ? '外へ出る熱はわずか' : '外へ出る熱');
    };
  },
});

// ---- ③ 月が遠ざかり、1日が長くなる ----
const DAY = T => 24 + T * 1e6 * .002 / 3600, MOON = T => 384400 + T * 3800;
figure('fig3d-3', {
  bg: 0x0a1226, size: 8, fov: 30, hemi: .5, sunI: 2.6, swing: 0.05, shadows: false, cam: { tgt: [0, 0, 0], dist: 21, th: 0, ph: 0.82 },
  ctl: [{ id: 'T', label: '時間を進める', min: 0, max: 50, step: 1, val: 0, fmt: v => v ? v + '億年後' : '今' }],
  build(s) {
    const { scene } = s; { const n = 260, p = new Float32Array(n * 3); for (let i = 0; i < n; i++) { const y = R() * 2 - 1, f = R() * 6.283, q = Math.sqrt(1 - y * y); p.set([90 * q * Math.cos(f), 90 * y, 90 * q * Math.sin(f)], i * 3); } const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(p, 3)); scene.add(new THREE.Points(g, new THREE.PointsMaterial({ color: 0xffffff, size: 2, sizeAttenuation: false, transparent: true, opacity: .6 }))); }
    const cv = document.createElement('canvas'); cv.width = 512; cv.height = 256; const c = cv.getContext('2d'); c.fillStyle = '#d8b98a'; c.fillRect(0, 0, 512, 256); c.fillStyle = '#5d8f4e'; for (let i = 0; i < 26; i++) { c.beginPath(); c.ellipse(R() * 512, 40 + R() * 176, 14 + R() * 38, 10 + R() * 24, R() * 3, 0, 7); c.fill(); } const tx = new THREE.CanvasTexture(cv); tx.colorSpace = THREE.SRGBColorSpace;
    const E = add(s, new THREE.SphereGeometry(1.45, 48, 32), mat(0xffffff, { map: tx }), [0, 0, 0]), stick = add(s, new THREE.CylinderGeometry(.05, .05, .55, 10), mat(0xff6a45, { emissive: 0xa02a10 }), [0, 0, 1.55], E); stick.rotation.x = Math.PI / 2; const fl = add(s, new THREE.SphereGeometry(.13, 14, 10), mat(0xff6a45, { emissive: 0xc0380f }), [0, 0, 1.88], E);
    const bulge = new THREE.Group(); scene.add(bulge); const w = add(s, new THREE.SphereGeometry(1.6, 48, 32), mat(0x49a5ee, { transparent: true, opacity: .5, roughness: .12, depthWrite: false }), [0, 0, 0], bulge); w.scale.set(1.36, .96, .98);
    const mn = add(s, new THREE.SphereGeometry(.5, 32, 22), mat(0xd9d6cd, { emissive: 0x2b2a28 }), [0, 0, 0]);
    const ring = (r, col, o, seg = 128) => { const m = new THREE.Mesh(new THREE.TorusGeometry(1, .012, 8, seg), new THREE.MeshBasicMaterial({ color: col, transparent: true, opacity: o, toneMapped: false })); m.rotation.x = Math.PI / 2; m.scale.set(r, r, 1); scene.add(m); return m; };
    const R0 = 4.5; ring(R0, 0x9fb4d6, .55); const orb = ring(R0, 0xffcf5a, .95);
    const pull = arrow(0xff7a4d, .1); scene.add(pull);
    const brake = new THREE.Mesh(new THREE.TorusGeometry(2.65, .06, 10, 50, 1.15), new THREE.MeshBasicMaterial({ color: 0x6fd0ff, toneMapped: false })), bh = new THREE.Mesh(new THREE.ConeGeometry(.19, .46, 16), brake.material), bG = new THREE.Group(); brake.rotation.x = Math.PI / 2; bG.add(brake, bh); bh.position.set(2.65 * Math.cos(1.2), 0, 2.65 * Math.sin(1.2)); bh.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), new THREE.Vector3(-Math.sin(1.2), 0, Math.cos(1.2))); scene.add(bG); bG.rotation.y = -.75;
    const lM = s.label('月', [0, 0, 0], { acc: true }), lD = s.label('1日 24時間', [0, 0, 0], { dk: true }), lB = s.label('海のふくらみ', [0, 0, 0]), lP = s.label('前へ引っぱられる', [0, 0, 0]), l0 = s.label('今の月の道', [0, 0, 0], { dk: true, pri: -1 }), lK = s.label('回転にブレーキ', [0, 0, 0]);
    let T = 0, am = -.75, ae = 0;
    return (t, dt) => {
      T += (s.v.T - T) * Math.min(1, dt * 3.5); const day = DAY(T), k = MOON(T) / 384400, r = R0 * k; am += dt * .1 * Math.pow(k, -1.5); ae += dt * 1.9 * 24 / day; E.rotation.y = ae;
      const mx = Math.cos(am) * r, mz = -Math.sin(am) * r; mn.position.set(mx, 0, mz); mn.rotation.y = am; orb.scale.set(r, r, 1); const lead = am + .34; bulge.rotation.y = lead;
      const bx = Math.cos(lead) * 2.15, bz = -Math.sin(lead) * 2.15; const tx2 = -Math.sin(am), tz = -Math.cos(am), g = 1.05 + .2 * Math.sin(t * 3); pull.set([mx + tx2 * .55, 0, mz + tz * .55], [mx + tx2 * (.55 + g), 0, mz + tz * (.55 + g)]);
      bG.visible = true; bG.rotation.y = Math.PI + .5 + Math.sin(t * 1.6) * .08;
      lM.at(mx, -1.75, mz); lM.set('月まで 約' + (MOON(T) / 1e4).toFixed(1) + '万km'); lD.at(0, -1.4, 3.1); lD.set('1日 約' + day.toFixed(1).replace(/\.0$/, '') + '時間'); lB.show = mz > 0; lB.at(bx * 1.25, 1.1, bz * 1.1 - 1.6); lP.at(mx + tx2 * 2.3, 0, mz + tz * 2.3); l0.show = k > 1.12; l0.at(Math.cos(am + 2.3) * R0, 0, -Math.sin(am + 2.3) * R0); lK.at(-3.5, 0, -2.6);
    };
  },
});
