// 流星便：解説の3D図解（①弾の曲がり方 ②スイングバイ ③光もブラックホールで曲がる）
import { THREE, figure, mat } from '../../assets/three/fig3d.js';
import { arrow } from '../../assets/three/anim3d.js';
const V = (x, y, z) => new THREE.Vector3(x, y, z), glowM = (c, o = 1) => new THREE.MeshBasicMaterial({ color: c, transparent: o < 1, opacity: o, toneMapped: false });
const dots = (s, n, r, c) => { const m = new THREE.InstancedMesh(new THREE.SphereGeometry(r, 12, 9), glowM(c), n); m.frustumCulled = false; m.count = 0; s.scene.add(m); return m; }, M4 = new THREE.Matrix4();
const put = (im, i, p, k = 1) => { M4.makeScale(k, k, k); M4.setPosition(p.x, p.y, p.z); im.setMatrixAt(i, M4); };
const tubeOf = (pts, r, m) => new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), Math.min(220, pts.length * 2), r, 7), m);
const stars = (s, n = 260, r = 60) => { const p = []; for (let i = 0; i < n; i++) { const v = V(Math.random() - 0.5, Math.random() - 0.5, Math.random() - 0.5).normalize().multiplyScalar(r); p.push(v.x, v.y, v.z); } const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(p, 3)); s.scene.add(new THREE.Points(g, new THREE.PointsMaterial({ color: 0xbfd0e6, size: 0.16, transparent: true, opacity: 0.7 }))); };
const planet = (r, c) => { const cv = document.createElement('canvas'); cv.width = 256; cv.height = 128; const g = cv.getContext('2d'); g.fillStyle = c[0]; g.fillRect(0, 0, 256, 128); let q = 7; const R = () => (q = q * 16807 % 2147483647) / 2147483647; for (let i = 0; i < 90; i++) { g.fillStyle = c[1 + (i % (c.length - 1))]; g.globalAlpha = 0.35; g.beginPath(); g.ellipse(R() * 256, R() * 128, 3 + R() * 15, 2 + R() * 8, 0, 0, 7); g.fill(); } const t = new THREE.CanvasTexture(cv); t.colorSpace = THREE.SRGBColorSpace; return new THREE.Mesh(new THREE.SphereGeometry(r, 48, 32), new THREE.MeshStandardMaterial({ map: t, roughness: 0.95 })); };

// ---- ① ゲームと同じ計算で、弾の道を見る ----
figure('fig3d-1', {
  bg: 0x070b16, size: 9, fov: 30, hemi: 0.5, sunI: 3.2, swing: 0.10, shadows: false, cam: { tgt: [0.2, -0.75, 0], dist: 18, th: 0.0, ph: 0.4 },
  ctl: [{ id: 'v', label: '弾の速さ', min: 12, max: 60, step: 1, val: 29, fmt: v => v + (v === 29 ? '（プラズマ弾）' : v === 18 ? '（質量弾くらい）' : '') }, { id: 'm', label: '星の引力の強さ', min: 0, max: 1500, step: 20, val: 520, fmt: v => v + (v === 520 ? '（月）' : v === 1500 ? '（中性子星）' : v === 0 ? '（引力なし）' : '') }],
  build(s) {
    stars(s); const K = 0.36, R0 = 2.5 * K, b = 4.2, st = planet(R0, ['#8f8a84', '#6f6b66', '#b3aea6', '#55514d']); s.scene.add(st); const gp = []; for (let i = -14; i <= 14; i++) for (let j = -28; j < 28; j++) { const u = i * 0.6, a = j * 0.3, b2 = a + 0.3; gp.push(u, 0, a, u, 0, b2, a, 0, u, b2, 0, u); } const gg = new THREE.BufferGeometry(); gg.setAttribute('position', new THREE.Float32BufferAttribute(gp, 3)); const grid = new THREE.LineSegments(gg, new THREE.LineBasicMaterial({ color: 0x3d6ea8, transparent: true, opacity: 0.62 })), G = gg.attributes.position, base = G.array.slice(); s.scene.add(grid); grid.position.y = -1.55;
    let line = null, mk = null; const eq = dots(s, 80, 0.06, 0xffc46b), bul = new THREE.Mesh(new THREE.SphereGeometry(0.13, 20, 14), glowM(0x8fd8ff)); s.scene.add(bul); const gun = new THREE.Mesh(new THREE.ConeGeometry(0.24, 0.8, 20), mat(0xdfe6ec)); gun.rotation.z = -Math.PI / 2; gun.position.set(-17.6 * K, b * K, 0); s.scene.add(gun);
    const L = s.label('曲がった角度', [5.4, 1.9, 0], { acc: true }); s.label('同じ時間ごとの、弾の場所', [-3.4, b * K + 0.35, 0], { dk: true }); let P = [], dtS = 0.004, key = '', T = 0;
    const calc = () => { const { v, m } = s.v; let x = -16.5, y = b, vx = v, vy = 0, hit = false; P = [[x, y]]; for (let i = 0; i < 4000; i++) { const r2 = Math.max(x * x + y * y, 1), a = -m / (r2 * Math.sqrt(r2)); vx += x * a * dtS; vy += y * a * dtS; x += vx * dtS; y += vy * dtS; P.push([x, y]); if (x * x + y * y < 6.25) { hit = true; break; } if (x > 17 || Math.abs(y) > 13 || x < -18) break; } if (line) { line.removeFromParent(); line.geometry.dispose(); } const n = Math.max(1, Math.floor(P.length / 70)); line = tubeOf(P.filter((_, i) => i % n === 0 || i === P.length - 1).map(p => V(p[0] * K, p[1] * K, 0)), 0.022, glowM(0x5cc3ff, 0.75)); s.scene.add(line);
      let c = 0; for (let i = 0; i < P.length && c < 80; i += Math.round(0.05 / dtS)) put(eq, c++, V(P[i][0] * K, P[i][1] * K, 0)); eq.count = c; eq.instanceMatrix.needsUpdate = true; const ang = Math.abs(Math.atan2(vy, vx) * 180 / Math.PI); L.set(hit ? '星に当たった！' : `曲がった角度 約${Math.round(ang)}度`); const e = P[P.length - 1]; L.at(Math.max(-5, Math.min(5, e[0] * K)), Math.max(-2.2, Math.min(2.2, e[1] * K)) + 0.25, 0);
      for (let i = 0; i < G.count; i++) { const gx = base[i * 3], gz = base[i * 3 + 2]; G.setY(i, -Math.min(3.2, m * 0.0026 / Math.sqrt(gx * gx + gz * gz + 0.55))); } G.needsUpdate = true; T = 0; };
    return (t, dt) => { const k = s.v.v + '/' + s.v.m; if (k !== key) { key = k; calc(); } T += dt * 0.42; const i = Math.min(P.length - 1, Math.floor(T / dtS)); if (T / dtS > P.length + 60) T = 0; bul.position.set(P[i][0] * K, P[i][1] * K, 0); st.rotation.y = t * 0.15; };
  }
});

// ---- ② スイングバイ（二体問題の式で計算した道） ----
const SW = (() => { const a = 1.15, e = Math.SQRT2, w = 1, c = Math.cos(Math.PI * 0.75), sn = Math.sin(Math.PI * 0.75); return { a, U: 1.3, at(t) { const M = t * w / a; let F = Math.asinh(M / e); for (let i = 0; i < 9; i++) F -= (e * Math.sinh(F) - F - M) / (e * Math.cosh(F) - 1); const x = a * (e - Math.cosh(F)), y = -a * Math.sqrt(e * e - 1) * Math.sinh(F); return [x * c - y * sn, x * sn + y * c]; } }; })();
figure('fig3d-2', {
  bg: 0x070b16, size: 9, fov: 30, hemi: 0.6, sunI: 3, swing: 0.08, shadows: false, auto: 8, cam: { tgt: [0, 0, 0], dist: 15, th: 0, ph: 0.95 },
  steps: [{ b: '①惑星から見る', note: '惑星といっしょに動きながら見ると、近づく速さと、はなれる速さは同じ。向きだけが変わります。', cam: { tgt: [1.6, 0, 1.7], dist: 12.5, th: 0, ph: 0.95 } }, { b: '②太陽から見る', note: '惑星も走っています。惑星が進む向きへ曲げられると、惑星の速さがたされて、はなれるときの方が速くなります。', cam: { tgt: [2.1, 0, 1.6], dist: 19.6, th: 0, ph: 0.95 } }],
  build(s) {
    stars(s); const T0 = 3.6, p = planet(0.32, ['#c79a63', '#8a5b36', '#e2c59a', '#6b4429']); s.scene.add(p); const ship = new THREE.Mesh(new THREE.ConeGeometry(0.15, 0.5, 18), mat(0xf2f5f8, { emissive: 0x4a6f96 })); s.scene.add(ship); const tr = dots(s, 60, 0.045, 0xffc46b), pt = dots(s, 60, 0.03, 0x9a7a55);
    const A = arrow(0x5cc3ff, 0.055), B = arrow(0xff8a5c, 0.055), U = arrow(0xc79a63, 0.045); s.scene.add(A.g || A, B.g || B, U.g || U); const la = s.label('', [0, 0, 0], { pri: 2 }), lb = s.label('', [0, 0, 0], { acc: true }), lp = s.label('惑星', [0, 0.5, 0], { dk: true, obj: p }), lu = s.label('惑星が進む向き', [0, 0, 0], { dk: true });
    const pos = (t, sun) => { const [x, y] = SW.at(t), o = sun ? SW.U * t : 0; return V(x + o, 0, -y); }; let tm = -T0;
    const setA = (ar, from, dir, len) => { const f = from.clone(), to = f.clone().addScaledVector(dir.clone().normalize(), len); if (ar.set) ar.set(f, to); };
    s.onStep = () => { tm = -T0; };
    return (t, dt) => { const sun = s.step === 1; tm += dt * 1.5; if (tm > T0 + 0.8) tm = -T0; const c = Math.min(T0, tm); p.position.set(sun ? SW.U * c : 0, 0, 0); p.rotation.y = t * 0.4; const a = pos(c, sun), b = pos(c + 0.02, sun); ship.position.copy(a); ship.quaternion.setFromUnitVectors(V(0, 1, 0), b.clone().sub(a).normalize());
      let n = 0, m = 0; for (let q = -T0; q <= c && n < 60; q += T0 * 2 / 46) { put(tr, n++, pos(q, sun)); if (sun) put(pt, m++, V(SW.U * q, 0, 0)); } tr.count = n; pt.count = m; tr.instanceMatrix.needsUpdate = pt.instanceMatrix.needsUpdate = true;
      const vi = sun ? V(SW.U, 0, -1) : V(0, 0, -1), vo = sun ? V(SW.U + 1, 0, 0) : V(1, 0, 0), si = vi.length(), so = vo.length(), s0 = pos(-T0, sun), s1 = pos(T0, sun); setA(A, s0.clone().add(V(-0.35, 0, 0)), vi, si * 1.1); setA(B, s1.clone().add(V(-0.6, 0, sun ? -0.42 : -0.4)), vo, so * 1.1); la.set(`近づくとき 速さ${si.toFixed(1)}`); la.at(s0.x + (sun ? 2.6 : 1.3), 0, s0.z + (sun ? 0.55 : -0.1)); lb.set(`はなれるとき 速さ${so.toFixed(1)}`); lb.at(s1.x + 0.3, 0, s1.z - 0.8); lu.show = sun; const u = U.g || U; u.visible = sun; if (sun) { setA(U, V(SW.U * c + 0.45, 0, 0), V(1, 0, 0), 1.1); lu.at(SW.U * c + 1.1, 0, 1.15); } };
  }
});

// ---- ③ 光の道（シュワルツシルト解の式で計算） ----
const ray = b => { let x = -9, y = b, vx = 1, vy = 0; const h2 = b * b, P = [V(x, y, 0)]; let cap = false; for (let i = 0; i < 1600; i++) { const r = Math.hypot(x, y); if (r < 1) { cap = true; break; } const d = Math.min(0.12, r * 0.03), a = -1.5 * h2 / r ** 5; vx += x * a * d; vy += y * a * d; x += vx * d; y += vy * d; if (i % 6 === 0) P.push(V(x, y, 0)); if (Math.hypot(x, y) > 9.6 && i > 60) break; } P.push(V(x, y, 0)); return { P, cap }; };
figure('fig3d-3', {
  bg: 0x04060d, size: 9, fov: 30, hemi: 0.6, sunI: 2, swing: 0.16, shadows: false, auto: 7, cam: { tgt: [0, 0, 0], dist: 21, th: 0.5, ph: 0.3 },
  steps: [{ b: '①遠くを通る光', note: 'ブラックホールから遠いところを通る光は、少しだけ曲がります。' }, { b: '②近くを通る光', note: '近くを通る光ほど大きく曲がり、ぐるりと回りこむ光もあります。' }, { b: '③近すぎる光', note: '点線の輪より内側をねらった光は、出てこられません。だから、そこが黒い「影」になります。' }],
  build(s) {
    stars(s); const S = 0.72, g = new THREE.Group(); g.scale.setScalar(S); s.scene.add(g); g.add(new THREE.Mesh(new THREE.SphereGeometry(1, 48, 32), new THREE.MeshBasicMaterial({ color: 0x000000 }))); g.add(new THREE.Mesh(new THREE.SphereGeometry(1.03, 48, 32), new THREE.MeshBasicMaterial({ color: 0xff9a4a, side: THREE.BackSide, toneMapped: false })));
    const ringG = new THREE.Group(); for (let i = 0; i < 40; i++) { const m = new THREE.Mesh(new THREE.TorusGeometry(2.598, 0.035, 6, 6, Math.PI * 2 / 80), glowM(0xffffff, 0.9)); m.rotation.z = i / 40 * Math.PI * 2; ringG.add(m); } ringG.rotation.y = Math.PI / 2; ringG.position.x = -8.6; g.add(ringG); s.label('ブラックホール', [0, 0.85, 0], { dk: true }); s.label('影のふち（本体の約2.6倍）', [-8.6 * S, 2.8 * S, 0], { pri: 1 }); s.label('光はこちらから', [-9 * S, -4.6 * S, 0], { dk: true });
    const sets = [[5.6, 6.6], [2.68, 3.0, 3.8], [0.7, 1.5, 2.3]].map((bs, k) => { const o = new THREE.Group(), fl = []; g.add(o); for (const b of bs) { const { P, cap } = ray(b), c = new THREE.CatmullRomCurve3(P); for (let i = 0; i < 6; i++) { const m = new THREE.Mesh(new THREE.TubeGeometry(c, 130, 0.028, 6), glowM(k === 2 ? 0xd66bff : k === 1 ? 0xffb04a : 0xffe39a, 0.55)); m.rotation.x = i / 6 * Math.PI * 2 + bs.indexOf(b) * 0.35; o.add(m); fl.push({ c, r: m.rotation.x, L: c.getLength(), cap, o: Math.random() }); } } return { o, fl }; });
    const ph = dots(s, 90, 0.075, 0xffffff), p = V(0, 0, 0);
    return t => { let n = 0; sets.forEach(({ o, fl }, k) => { o.visible = k === s.step; if (k !== s.step) return; for (const f of fl) for (let j = 0; j < 4 && n < 90; j++) { const u = (t * 2.6 / f.L + f.o + j / 4) % 1; f.c.getPoint(u, p); p.applyAxisAngle(V(1, 0, 0), f.r).multiplyScalar(S); put(ph, n++, p); } }); ph.count = n; ph.instanceMatrix.needsUpdate = true; };
  }
});
