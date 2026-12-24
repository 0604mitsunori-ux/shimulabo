// もし宇宙人を発見すると？：解説の3D図解（①電波は広がるほど弱くなる ②星の前を惑星が横切ると暗くなる ③返事を待つ年数のくらべっこ）
import { THREE, figure, ground, add, mat } from '../../assets/three/fig3d.js';
import { person, rbox } from '../../assets/three/kit3d.js';
let sd = 7; const R = () => { sd = (sd * 16807) % 2147483647; return sd / 2147483647; };
const cl = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x)), sm = x => { x = cl(x); return x * x * (3 - 2 * x); }, mix = (a, b, k) => a + (b - a) * k;
const gTex = (() => { const c = document.createElement('canvas'); c.width = c.height = 128; const g = c.getContext('2d'), q = g.createRadialGradient(64, 64, 0, 64, 64, 64); q.addColorStop(0, 'rgba(255,255,255,1)'); q.addColorStop(.3, 'rgba(255,255,255,.4)'); q.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = q; g.fillRect(0, 0, 128, 128); return new THREE.CanvasTexture(c); })();
const glow = (c, s, o) => { const m = new THREE.Sprite(new THREE.SpriteMaterial({ map: gTex, color: c, transparent: true, opacity: o, depthWrite: false, blending: THREE.AdditiveBlending, toneMapped: false })); m.scale.setScalar(s); return m; };
const stars = (s, n = 260, r = 60) => { const P = new Float32Array(n * 3); for (let i = 0; i < n; i++) { const q = R() * 2 - 1, a = R() * 6.283, c = Math.sqrt(1 - q * q); P.set([r * c * Math.cos(a), r * q, r * c * Math.sin(a)], i * 3); } const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(P, 3)); const m = new THREE.Points(g, new THREE.PointsMaterial({ map: gTex, color: 0xbcd4ff, size: 2.4, sizeAttenuation: false, transparent: true, opacity: .8, depthWrite: false })); m.frustumCulled = false; s.scene.add(m); return m; };
const M4 = new THREE.Matrix4(), V = (x, y, z) => new THREE.Vector3(x, y, z);

// ---- ① 距離が2倍で4分の1 ----
figure('fig3d-1', {
  bg: 0x0d1c33, size: 8, fov: 30, hemi: 1.5, swing: .1, auto: 6.5, cam: { tgt: [-.75, .15, 0], dist: 12.6, th: .56, ph: .3 },
  steps: [
    { b: '①距離1', note: '電波のつぶが36こ、1まいの窓に入りました。これを「強さ1」とします。' },
    { b: '②距離2倍', note: '同じ36こが、4まい分に広がりました。1まいに入るのは9こ。強さは4分の1です。' },
    { b: '③距離3倍', note: '9まい分に広がって、1まいに入るのは4こ。強さは9分の1。遠い星の信号が弱いのは、このためです。' },
  ],
  build(s) {
    stars(s); const O = V(-4.4, 0, 0), U = 2.55, W = 1.02, sc = s.scene;
    const src = new THREE.Group(); src.position.copy(O); sc.add(src); const sp = add(s, new THREE.SphereGeometry(.3, 28, 20), mat(0xffc257, { emissive: 0xff9a2c, emissiveIntensity: .9 }), [0, 0, 0], src); sp.castShadow = false; src.add(glow(0xffb84a, 2.4, .8));
    const frames = [1, 2, 3].map(d => { const g = new THREE.Group(); g.position.set(O.x + U * d, 0, 0); sc.add(g); const cells = []; for (let i = 0; i < d; i++) for (let j = 0; j < d; j++) { const y = (i - (d - 1) / 2) * W, z = (j - (d - 1) / 2) * W, hit = i === d - 1 && j === d - 1; const p = new THREE.Mesh(new THREE.PlaneGeometry(W * .94, W * .94), new THREE.MeshBasicMaterial({ color: hit ? 0x37d6a8 : 0x5b7fb8, transparent: true, opacity: hit ? .42 : .16, side: THREE.DoubleSide, depthWrite: false })); p.rotation.y = Math.PI / 2; p.position.set(0, y, z); g.add(p); const e = new THREE.LineLoop(new THREE.BufferGeometry().setFromPoints([V(0, y - W * .48, z - W * .48), V(0, y + W * .48, z - W * .48), V(0, y + W * .48, z + W * .48), V(0, y - W * .48, z + W * .48)]), new THREE.LineBasicMaterial({ color: hit ? 0x7dffd6 : 0x86a6d8, transparent: true })); g.add(e); cells.push([p, e, hit]); } g.userData.c = cells; return g; });
    const ln = []; for (const a of [-1, 1]) for (const b of [-1, 1]) { const l = new THREE.Line(new THREE.BufferGeometry().setFromPoints([O, V(O.x + U * 3, a * W * 1.5, b * W * 1.5)]), new THREE.LineBasicMaterial({ color: 0xffd58a, transparent: true, opacity: .4 })); sc.add(l); ln.push(l); }
    const N = 36, im = new THREE.InstancedMesh(new THREE.SphereGeometry(.055, 12, 9), new THREE.MeshBasicMaterial({ color: 0xffe08a, toneMapped: false }), N); im.frustumCulled = false; sc.add(im);
    const sh = [0, 1, 2].map(() => { const m = new THREE.Mesh(new THREE.SphereGeometry(1, 30, 20, -.42, .84, Math.PI / 2 - .42, .84), new THREE.MeshBasicMaterial({ color: 0x7fd8ff, transparent: true, opacity: .2, side: THREE.DoubleSide, depthWrite: false })); m.rotation.y = Math.PI; m.position.copy(O); sc.add(m); return m; });
    s.label('電波のもと', [O.x, .55, 0], { dk: true }); const L = [1, 2, 3].map((d, i) => s.label(['強さ 1', '強さ 1/4', '強さ 1/9'][i], [O.x + U * d, W * d / 2 + .1, 0], { acc: true }));
    let d = 1;
    return (t, dt) => {
      const k = s.step + 1; d += (k - d) * Math.min(1, dt * 4); const c = (s.st % 3.6) / 3.6, u = sm(c / .5), x = U * k * u;
      for (let i = 0; i < N; i++) { const y = ((i % 6) - 2.5) / 6 * W * k * u, z = (Math.floor(i / 6) - 2.5) / 6 * W * k * u, q = u < .02 ? .3 : 1; M4.makeScale(q, q, q); M4.setPosition(O.x + x, y, z); im.setMatrixAt(i, M4); } im.instanceMatrix.needsUpdate = true;
      frames.forEach((g, i) => { const on = i === s.step; g.userData.c.forEach(([p, e, h]) => { p.material.opacity = (on ? (h ? .5 : .2) : .05); e.material.opacity = on ? 1 : .22; }); L[i].show = i <= s.step; });
      sh.forEach((m, i) => { const q = (t * .16 + i / 3) % 1; m.scale.setScalar(.3 + q * 8.6); m.material.opacity = .1 * (1 - q); });
    };
  },
});

// ---- ② 星の前を横切ると暗くなる ----
figure('fig3d-2', {
  bg: 0x0a0f22, size: 7, fov: 30, hemi: .7, shadows: false, swing: .05, auto: 8, cam: { tgt: [0, -.55, 0], dist: 14.5, th: .16, ph: .16 },
  steps: [
    { b: '①地球と太陽', note: '太陽は、地球の約109倍の大きさ。地球が前を横切っても、暗くなるのは約0.008%だけです。' },
    { b: '②小さな星', note: 'トラピスト1は小さな星。地球くらいの惑星でも、約0.5%暗くなるので、見つけやすくなります。' },
    { b: '③ななめの道', note: '道がかたむいていると、星の前を通りません。暗くならないので、この方法では見つけられません。' },
  ],
  build(s) {
    stars(s, 200); const RS = 1.7, sc = s.scene, up = new THREE.Group(); up.position.y = 1; sc.add(up);
    const cv = document.createElement('canvas'); cv.width = 512; cv.height = 256; const g = cv.getContext('2d'); g.fillStyle = '#dcdcdc'; g.fillRect(0, 0, 512, 256); for (let i = 0; i < 700; i++) { g.fillStyle = R() < .5 ? 'rgba(255,255,255,.3)' : 'rgba(150,150,150,.22)'; g.beginPath(); g.ellipse(R() * 512, R() * 256, 3 + R() * 8, 2 + R() * 5, 0, 0, 7); g.fill(); } const tx = new THREE.CanvasTexture(cv); tx.colorSpace = THREE.SRGBColorSpace;
    const st = new THREE.Mesh(new THREE.SphereGeometry(RS, 56, 38), new THREE.MeshBasicMaterial({ map: tx, color: 0xffc85a, toneMapped: false })); up.add(st); const h1 = glow(0xffb040, 7.6, .55); h1.position.z = -.5; up.add(h1);
    const orb = new THREE.Group(); up.add(orb); const RO = 3.7, ring = new THREE.Mesh(new THREE.TorusGeometry(RO, .014, 6, 120), new THREE.MeshBasicMaterial({ color: 0x86b4e8, transparent: true, opacity: .75 })); ring.rotation.x = Math.PI / 2; orb.add(ring);
    const pl = new THREE.Mesh(new THREE.SphereGeometry(1, 28, 20), mat(0x26456a, { roughness: .8 })); orb.add(pl); const mk = new THREE.Mesh(new THREE.TorusGeometry(.2, .018, 6, 40), new THREE.MeshBasicMaterial({ color: 0x8ff0ff, toneMapped: false })); orb.add(mk);
    // 明るさのグラフ（たての目もりは①②③で同じ）
    const B = new THREE.Group(); B.position.set(0, -2.85, .6); sc.add(B); const bd = new THREE.Mesh(rbox(7, 1.9, .12, .06), mat(0x16233f, { roughness: .9 })); bd.position.z = -.1; B.add(bd); const ax = new THREE.Line(new THREE.BufferGeometry().setFromPoints([V(-3.2, .55, 0), V(3.2, .55, 0)]), new THREE.LineBasicMaterial({ color: 0x5a78a8 })); B.add(ax);
    const NP = 160, P = new Float32Array(NP * 3), cg = new THREE.BufferGeometry(); cg.setAttribute('position', new THREE.BufferAttribute(P, 3)); const cu = [0, .018, -.018].map(o => { const l = new THREE.Line(cg, new THREE.LineBasicMaterial({ color: 0xffd76a, toneMapped: false })); l.position.set(0, o, .04); l.frustumCulled = false; B.add(l); return l; }); const dot = glow(0xffffff, .6, 1); B.add(dot);
    const dep = [(6371 / 695700) ** 2, (.92 * 6371 / (.1192 * 695700)) ** 2, 0], HS = 1.1 / dep[1], col = [0xffc85a, 0xff7a48, 0xff7a48], c1 = new THREE.Color();
    const lb = s.label('星の明るさ', [-2.6, -2.05, .7], { dk: true }), lp = s.label('地球', [0, 0, 0], { acc: true }), ld = s.label('', [1.9, -3.75, .8], { acc: true }), ls = s.label('太陽', [0, 2.9, 0], { dk: true });
    let tilt = 0, a = -1.2;
    return (t, dt) => {
      const i = s.step; tilt += ((i === 2 ? .62 : .0) - tilt) * Math.min(1, dt * 3); orb.rotation.x = tilt; a += dt * .75; const w = ((a + Math.PI) % (2 * Math.PI) + 2 * Math.PI) % (2 * Math.PI) - Math.PI; const x = Math.sin(a) * RO, z = Math.cos(a) * RO; pl.position.set(x, 0, z); const rp = i === 0 ? RS / 109.2 : RS * .0707; pl.scale.setScalar(rp); mk.position.copy(pl.position); mk.visible = i === 0; mk.rotation.x = -tilt; st.material.color.lerp(c1.set(col[i]), Math.min(1, dt * 4)); h1.material.color.copy(st.material.color); st.rotation.y = t * .06;
      const half = Math.asin(RS / RO), dip = q => dep[i] * HS * cl((half - Math.abs(q)) / .07); for (let n = 0; n < NP; n++) { const q = (n / (NP - 1) - .5) * 3.2; P[n * 3] = q * 2; P[n * 3 + 1] = .55 - dip(q); } cg.attributes.position.needsUpdate = true; const on = Math.abs(w) < 1.6; dot.visible = on; dot.position.set(w * 2, .55 - dip(w), .1);
      const b = 1 - (i === 1 ? .1 * cl((half - Math.abs(w)) / .07) : 0); h1.material.opacity = .55 * b;
      ls.set(i === 0 ? '太陽' : 'トラピスト1（同じ大きさに拡大）'); lp.set(i === 0 ? '地球' : '惑星'); const wy = 1 + Math.sin(-tilt) * z * 1, wz = Math.cos(tilt) * z; lp.at(x, wy + .3, wz); lp.show = z > -1; ld.set(i === 0 ? '約0.008% 暗くなる' : i === 1 ? '約0.5% 暗くなる' : '暗くならない');
    };
  },
});

// ---- ③ 返事を待つ年数 ----
const YR = [['プロキシマb', 8.488, 0xff8a5c, '約8.5年'], ['ティーガーデンb', 24.988, 0xffb04a, '約25年'], ['人の一生', 80, 0x6fd0b8, '80年（めやす）'], ['トラピスト1e', 81.081, 0xe2607a, '約81年'], ['TOI-700 d', 203.042, 0x9a86e8, '約203年'], ['ケプラー186f', 1158.465, 0x5a9ae8, '約1,158年']];
figure('fig3d-3', {
  bg: 0xdfeaf3, size: 16, fov: 30, far: 900, swing: .1, auto: 6.5, phMin: 0, cam: { tgt: [-2.2, 1.5, 0], dist: 11, th: .3, ph: .2 },
  steps: [
    { b: '①近い星', note: 'つみ木1こが10年。いちばん近い星でも、答えが返るまで約8年半。小学生が中学生や高校生になるくらいです。', cam: { tgt: [-3.1, 1.4, 0], dist: 10.8, th: .3, ph: .2 } },
    { b: '②一生ぶん', note: '約41光年のトラピスト1だと約81年。人の一生と同じくらい待つことになります。', cam: { tgt: [-.6, 4.4, 0], dist: 23, th: .28, ph: .16 } },
    { b: '③もっと遠く', note: '約580光年のケプラー186なら、約1,158年。答えを受け取るのは、ずっと先の時代の人です。', cam: { tgt: [5, 57, 0], dist: 225, th: .3, ph: .06 } },
  ],
  build(s) {
    const gd = ground(s, { r: 11, color: 0xeef3ee, edge: 0xc4d2cc, h: .4 }); gd.position.x = 1.6; const X0 = -4.6, GX = 2.35; let n = 0; YR.forEach(y => n += Math.ceil(y[1] / 10)); const im = new THREE.InstancedMesh(new THREE.BoxGeometry(1.3, .9, 1.3), mat(0xffffff, { roughness: .55 }), n); im.castShadow = im.receiveShadow = true; im.frustumCulled = false; s.scene.add(im); const c = new THREE.Color(), B = []; let k = 0; YR.forEach((y, i) => { const m = Math.ceil(y[1] / 10); for (let j = 0; j < m; j++) { const h = Math.min(1, y[1] / 10 - j); B.push([i, j, h]); c.set(y[2]).multiplyScalar(j % 2 ? .9 : 1.06); im.setColorAt(k++, c); } });
    const p = person({ h: 1.6, shirt: 0x2f8f9d }); p.position.set(X0 + GX * 2 + .1, 0, 1.55); s.scene.add(p);
    const L = YR.map((y, i) => s.label(y[0] + ' ' + y[3], [X0 + GX * i, y[1] / 10 + .15, 0], { acc: i === 5 || i === 0, pri: i === 5 ? 3 : 0 })); let T = 0;
    return (t, dt) => { T += dt; B.forEach(([i, j, h], q) => { const u = sm((T * (i === 5 ? 42 : 9) - j - i * 1.5) / 2), y = j + h / 2 + (1 - u) * 3; M4.makeScale(Math.max(.001, u), Math.max(.001, u * h), Math.max(.001, u)); M4.setPosition(X0 + GX * i, y, 0); im.setMatrixAt(q, M4); }); if (T < 9) im.instanceMatrix.needsUpdate = true; L.forEach((l, i) => { l.show = s.step === 0 ? i < 2 : s.step === 1 ? i < 4 && i !== 0 : i === 5 || i === 4; }); };
  },
});
