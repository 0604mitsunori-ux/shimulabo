// コリオリの力 3D（上の図の設定と動きを、そのまま立体にする）
// ① 回る円盤（半径1m → 5に拡大） ② 自転する地球儀と低気圧・高気圧の風 ③ 地上の風と大気の3つの循環
// 回るもの（円盤・地球）は rotG、止まっているもの（部屋・星・外から見た玉の通り道）は fixG。
// 視点の切りかえは「どちらを止めて見せるか」だけの違い。玉・空気の粒・循環の位置は、どれも上の図が計算した値を読む
import { THREE, createView, earthTexture, lonlat, EARTH_ROT_Y } from '../../assets/three/sim3d.js';
import { person } from '../../assets/three/kit3d.js';
const $ = id => document.getElementById(id);
const C = window.__cori, R = Math.PI / 180, RE = 5, PI = Math.PI;
if (!C) throw new Error('coriolis: hook');
const RM = matchMedia('(prefers-reduced-motion: reduce)').matches;
const v = createView($('view3d'), {
  views: { out: { tgt: [0, 0, 0], dist: 18, th: 0.5, ph: 0.62 }, rot: { tgt: [0, 0, 0], dist: 18, th: 0.5, ph: 0.62 }, top: { tgt: [0, 0, 0], dist: 19, th: 0, ph: 1.45 } },
  camRow: '#camRow3d', bg: 0xe6edf4, shadows: true, minDist: 8, maxDist: 60,
});
const { scene, camera } = v, SM = v.mobile;
v.hemi.intensity = 1.9; v.sun.intensity = 2.1; v.sun.position.set(-10, 26, 14);
{ const c = v.sun.shadow.camera; c.left = c.bottom = -11; c.right = c.top = 11; c.near = 1; c.far = 70; c.updateProjectionMatrix(); v.sun.shadow.normalBias = 0.04; }
// 左上の説明の箱と重ならないように、絵を画面の中で下・横へずらす
function shift(sx, sy) { camera.setViewOffset(1, 1, -sx, -sy, 1, 1); camera.aspect = (v.el.clientWidth || 16) / (v.el.clientHeight || 10); camera.updateProjectionMatrix(); }

const rotG = new THREE.Group(), fixG = new THREE.Group(); scene.add(rotG, fixG);
const std = (c, o) => new THREE.MeshStandardMaterial(Object.assign({ color: c, roughness: 0.75 }, o || {}));
const flat = (c, o) => new THREE.MeshBasicMaterial(Object.assign({ color: c }, o || {}));
const add = (p, geo, mat, x = 0, y = 0, z = 0) => { const m = new THREE.Mesh(geo, mat); m.position.set(x, y, z); p.add(m); return m; };
const anchor = (p, x, y, z) => { const o = new THREE.Object3D(); o.position.set(x, y, z); p.add(o); return o; };
const UP = new THREE.Vector3(0, 1, 0);
const tint = (l, c) => { l.el.style.color = c; return l; };

// 矢印の形（軸＋先）を1つにまとめる。向きは +y、長さ1、中心が原点
function arrowGeo(r = 0.05, hr = 0.15, hl = 0.36) {
  const a = new THREE.CylinderGeometry(r, r, 1 - hl, 8).translate(0, -hl / 2, 0).toNonIndexed(), b = new THREE.ConeGeometry(hr, hl, 12).translate(0, 0.5 - hl / 2, 0).toNonIndexed(), g = new THREE.BufferGeometry();
  for (const k of ['position', 'normal']) { const p = a.attributes[k].array, q = b.attributes[k].array, o = new Float32Array(p.length + q.length); o.set(p); o.set(q, p.length); g.setAttribute(k, new THREE.BufferAttribute(o, 3)); }
  return g;
}

// ==== ① 回る円盤（上の図の (x, y) → 3Dの (x, 高さ, −y)。上から見ると上の図と同じ向き） ====
const dRot = new THREE.Group(), dFix = new THREE.Group(); rotG.add(dRot); fixG.add(dFix);
{
  const d = add(dRot, new THREE.CylinderGeometry(RE, RE * 0.98, 0.34, 72), std(0xb45309), 0, -0.18, 0); d.castShadow = d.receiveShadow = true;
  for (let i = 0; i < 8; i++) { const s = add(dRot, new THREE.CircleGeometry(RE * 0.985, 12, i * PI / 4, PI / 4), std(i % 2 ? 0xfdeec2 : 0xf6dc98), 0, 0.005, 0); s.rotation.x = -PI / 2; s.receiveShadow = true; }
  const w = add(dRot, new THREE.CircleGeometry(RE * 0.985, 16, PI / 2 - PI / 9, PI * 2 / 9), flat(0xf59e0b, { transparent: true, opacity: 0.3, depthWrite: false }), 0, 0.012, 0); w.rotation.x = -PI / 2;   // 受ける人の側（上の図と同じしるし）
  add(dFix, new THREE.CylinderGeometry(0.9, 1.3, 0.7, 40), std(0x64748b), 0, -0.68, 0);
  const fl = add(dFix, new THREE.CircleGeometry(15, 64), std(0xdbe3ea), 0, -1.02, 0); fl.rotation.x = -PI / 2; fl.receiveShadow = true;
  const grid = new THREE.GridHelper(20, 10, 0xaab7c4, 0xc3cdd7); grid.position.y = -1.01; dFix.add(grid);
  [[0, -9, 0xe11d48], [9, 0, 0x64748b], [0, 9, 0x64748b], [-9, 0, 0x64748b]].forEach(([x, z, c]) => { const m = add(dFix, new THREE.CylinderGeometry(0.26, 0.26, 3, 20), std(c), x, 0.5, z); m.castShadow = true; add(dFix, new THREE.SphereGeometry(0.4, 20, 14), std(c), x, 2.1, z); });   // 部屋に固定した柱（赤が1本）
}
const pT = person({ h: 1.9, shirt: 0x16a34a }), pC = person({ h: 1.9, shirt: 0x2563eb }); dRot.add(pT, pC);
pT.rotation.y = PI; pC.position.set(0, 0, -RE * 0.95); pC.userData.part.armL.rotation.x = pC.userData.part.armR.rotation.x = -1.2; pT.userData.part.armR.rotation.x = -1.3;
[pT, pC].forEach(p => p.traverse(o => { if (o.isMesh) o.castShadow = true; }));
const ballR = add(dRot, new THREE.SphereGeometry(0.27, 24, 16), std(0xffffff, { roughness: 0.4 })), ballF = add(dFix, new THREE.SphereGeometry(0.27, 24, 16), ballR.material); ballR.castShadow = ballF.castShadow = true;
// 玉の跡＝平らな帯（円盤の上の赤）と、外から見た通り道（灰色）
const NP = 640;
function ribbon(col, parent, w, y) {
  const g = new THREE.BufferGeometry(), ix = []; g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(NP * 6), 3)); for (let i = 0; i < NP - 1; i++) { const a = i * 2; ix.push(a, a + 1, a + 2, a + 2, a + 1, a + 3); } g.setIndex(ix); g.setDrawRange(0, 0);
  const m = add(parent, g, flat(col, { transparent: true, side: THREE.DoubleSide, depthWrite: false }), 0, y, 0); m.frustumCulled = false; m.renderOrder = 2;
  m.userData.set = (n, at) => { n = Math.min(NP, n); const p = g.attributes.position; let dx = 0, dz = 1, A = at(0), B;
    for (let i = 0; i < n; i++) { B = i < n - 1 ? at(i + 1) : null; const P0 = A; if (B) { const l = Math.hypot(B[0] - P0[0], B[1] - P0[1]); if (l > 1e-5) { dx = (B[0] - P0[0]) / l; dz = (B[1] - P0[1]) / l; } A = B; }
      p.setXYZ(i * 2, P0[0] - dz * w / 2, 0, P0[1] + dx * w / 2); p.setXYZ(i * 2 + 1, P0[0] + dz * w / 2, 0, P0[1] - dx * w / 2); }
    p.needsUpdate = true; g.setDrawRange(0, Math.max(0, (n - 1) * 6)); };
  return m;
}
const setTrail = (l, pts, ix) => { const n = Math.min(NP, pts.length), s = pts.length / n; l.userData.set(n, i => { const q = pts[i === n - 1 ? pts.length - 1 : Math.floor(i * s)]; return [q[ix] * RE, -q[ix + 1] * RE]; }); };
const trF = [0, 1, 2].map(i => ribbon(0x475569, dFix, 0.13, 0.05 - i * 0.004)), trR = [0, 1, 2].map(i => ribbon(0xdc2626, dRot, 0.16, 0.04 - i * 0.004));
const arcR = ribbon(0x7c3aed, dRot, 0.1, 0.03);                                   // それた角度（いっしょに回る視点だけ）
const aim = new THREE.Line(new THREE.BufferGeometry().setFromPoints([new THREE.Vector3(0, 0.03, 0), new THREE.Vector3(0, 0.03, -RE)]), new THREE.LineDashedMaterial({ color: 0x1e293b, dashSize: 0.28, gapSize: 0.2 })); aim.computeLineDistances(); dRot.add(aim);
const force = add(dRot, arrowGeo(0.05, 0.15, 0.36), flat(0x7c3aed)); force.scale.setScalar(1.5);   // コリオリの力の向き（紫）
const spin = new THREE.Group(); dFix.add(spin); let spinS = 9;                    // 円盤の回る向き
function buildSpin(s) { spinS = s; while (spin.children.length) { spin.children[0].geometry.dispose(); spin.remove(spin.children[0]); } if (!s) return;
  for (const a0 of [200 * R, 20 * R]) { const p = []; for (let i = 0; i <= 14; i++) { const a = a0 + 50 * R * i / 14; p.push(new THREE.Vector3(5.7 * Math.cos(a), 0, -5.7 * Math.sin(a))); }
    const m = flat(0xb45309); add(spin, new THREE.TubeGeometry(new THREE.CatmullRomCurve3(p), 20, 0.09, 8), m);
    const a = s > 0 ? a0 + 50 * R : a0, h = add(spin, new THREE.ConeGeometry(0.26, 0.6, 14), m, 5.7 * Math.cos(a), 0, -5.7 * Math.sin(a)); h.quaternion.setFromUnitVectors(UP, new THREE.Vector3(-Math.sin(a) * s, 0, -Math.cos(a) * s)); } }
const aAng = anchor(dRot, 0, 0.1, 0);
const lThrow = tint(v.label('投げる人', [0, 0, 0], { obj: anchor(dRot, 0, 0, 0) }), '#15803d'), lCatch = tint(v.label('受ける人', [0, 0, 0], { obj: anchor(dRot, 0, 2.1, -RE * 0.95) }), '#1d4ed8');
lThrow.el.style.marginTop = '25px';                                                // 玉の通り道をかくさないように、足もとへ置く
const lAng = tint(v.label('', [0, 0, 0], { obj: aAng }), '#6d28d9'), lPost = v.label('部屋の柱（動かない）', [0, 0, 0], { obj: anchor(dFix, 0, 2.6, -9), sub: true });

// ==== ②③ 自転する地球儀 ====
const gRot = new THREE.Group(), gFix = new THREE.Group(), gCam = new THREE.Group(); rotG.add(gRot); fixG.add(gFix); scene.add(gCam);
const globe = add(gRot, new THREE.SphereGeometry(RE, 72, 48), std(0xffffff, { roughness: 0.95 })); globe.rotation.y = EARTH_ROT_Y;
earthTexture({ sea: '#9cc7e6', land: '#a9c58a' }).then(t => { globe.material.map = t; globe.material.needsUpdate = true; });
add(gRot, new THREE.CylinderGeometry(0.06, 0.06, RE * 2.44, 10), std(0xe2e8f0));
{ const p = []; let sd = 11; const rnd = () => (sd = (sd * 16807) % 2147483647) / 2147483647;                                   // 星（宇宙に固定。地球といっしょに回ると、星のほうが動いて見える）
  for (let i = 0; i < 420; i++) { const u = rnd() * 2 - 1, a = rnd() * 2 * PI, r = 90, k = Math.sqrt(1 - u * u); p.push(r * k * Math.cos(a), r * u, r * k * Math.sin(a)); }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(p, 3)); gFix.add(new THREE.Points(g, new THREE.PointsMaterial({ color: 0xdbeafe, size: SM ? 2.4 : 2.2, sizeAttenuation: false }))); }
[-60, -30, 0, 30, 60].forEach(la => { const m = add(gRot, new THREE.TorusGeometry(Math.cos(la * R) * RE * 1.002, la ? 0.016 : 0.03, 6, 96), flat(0x1e293b, { transparent: true, opacity: la ? 0.45 : 0.8 }), 0, Math.sin(la * R) * RE * 1.002, 0); m.rotation.x = PI / 2; });
const latC = add(gRot, new THREE.TorusGeometry(1, 0.06, 8, 96), flat(0xdc2626)); latC.rotation.x = PI / 2;
{ const p = []; for (let i = 0; i <= 20; i++) { const a = (200 + 260 * i / 20) * R; p.push(new THREE.Vector3(0.75 * Math.cos(a), 5.75, -0.75 * Math.sin(a))); }                                  // 自転の向き（北から見て反時計回り＝西から東へ）
  const m = flat(0xfb923c), a = 460 * R; add(gCam, new THREE.TubeGeometry(new THREE.CatmullRomCurve3(p), 40, 0.055, 8), m); const h = add(gCam, new THREE.ConeGeometry(0.17, 0.42, 14), m, 0.75 * Math.cos(a), 5.75, -0.75 * Math.sin(a)); h.quaternion.setFromUnitVectors(UP, new THREE.Vector3(-Math.sin(a), 0, -Math.cos(a))); }
const lLat = v.label('', [0, 0, 0], { accent: true }), lN = v.label('北極', [0, RE * 1.17, 0]), lS = v.label('南極', [0, -RE * 1.17, 0]); [lN, lS].forEach(l => { l.el.style.marginLeft = '-30px'; l.el.style.marginTop = '10px'; }); lLat.el.style.background = '#b91c1c'; lLat.el.style.borderColor = '#b91c1c';

// ---- ② 低気圧・高気圧（上の図の空気の粒を、選んだ緯度の地面にそのまま置く。x＝東、y＝北） ----
const PS = 1.9 / 94, RS = RE * 1.012, NT = 34, NQ = 64;
const surf = (x, y, h = 0) => { const X = x * PS, Z = -y * PS, r = RS + h; return [X, Math.sqrt(Math.max(0, r * r - X * X - Z * Z)), Z]; };
const sysG = [0, 1].map(k => {
  const cap = new THREE.CircleGeometry(100, 48, 0, PI * 2), p = cap.attributes.position; for (let i = 0; i < p.count; i++) { const q = surf(p.getX(i), p.getY(i)); p.setXYZ(i, ...q); }
  const rg = new THREE.RingGeometry(0, 100, 48, 8), rp = rg.attributes.position; for (let i = 0; i < rp.count; i++) rp.setXYZ(i, ...surf(rp.getX(i), rp.getY(i)));
  cap.dispose();
  const iso = []; [32, 63, 94].forEach(r => { for (let i = 0; i < 64; i++) for (const j of [i, i + 1]) iso.push(...surf(r * Math.cos(j * PI / 32), r * Math.sin(j * PI / 32), 0.012)); });
  const ig = new THREE.BufferGeometry(); ig.setAttribute('position', new THREE.Float32BufferAttribute(iso, 3));
  const tg = new THREE.BufferGeometry(); tg.setAttribute('position', new THREE.BufferAttribute(new Float32Array(NQ * NT * 6), 3)); tg.setDrawRange(0, 0);
  const hg = new THREE.ConeGeometry(0.055, 0.17, 7), col = k ? 0xea580c : 0x1d4ed8;
  const mats = [flat(k ? 0xfff3e6 : 0xeaf2ff, { transparent: true, opacity: 0.9 }), new THREE.LineBasicMaterial({ color: k ? 0xc2410c : 0x1e40af, transparent: true, opacity: 0.45 }), new THREE.LineBasicMaterial({ color: col, transparent: true, opacity: 0.75 }), flat(col)];
  let inst = null; const copies = [0, 1].map(() => { const g = new THREE.Group(); g.add(new THREE.Mesh(rg, mats[0]), new THREE.LineSegments(ig, mats[1])); const t = new THREE.LineSegments(tg, mats[2]); t.frustumCulled = false; g.add(t);
    const h = new THREE.InstancedMesh(hg, mats[3], NQ); h.frustumCulled = false; if (inst) h.instanceMatrix = inst.instanceMatrix; else inst = h; g.add(h); gRot.add(g); return { g, h, a: anchor(g, 0, RS * Math.cos(0.39), -RS * Math.sin(0.39)) }; });
  const labs = copies.map(c => { const l = tint(v.label(k ? '高気圧' : '低気圧', [0, 0, 0], { obj: c.a }), k ? '#c2410c' : '#1d4ed8'); l.a = c.a; return l; });
  return { tg, inst, copies, labs };
});
const E3 = new THREE.Vector3(), N3 = new THREE.Vector3(), U3 = new THREE.Vector3(), M4 = new THREE.Matrix4(), Q4 = new THREE.Quaternion(), S3 = new THREE.Vector3(1, 1, 1);
function placeSys(lat) {   // 低気圧と高気圧を、同じ緯度の上に交互に置く（高い緯度では重なるので数をへらす）
  const a = Math.abs(lat), two = a <= 50;
  sysG.forEach((s, k) => s.copies.forEach((c, i) => {
    const lo = 140 + (two ? k * 90 + i * 180 : k * 180), b = lo * R, la = lat * R; c.on = (two || i === 0) && !(k === 1 && a > 67); c.g.visible = c.on;
    E3.set(Math.cos(b), 0, -Math.sin(b)); U3.copy(lonlat(lo, lat, 1)); N3.set(Math.sin(la) * Math.sin(b), -Math.cos(la), Math.sin(la) * Math.cos(b));   // 東・上・南
    const down = lat > 50; c.a.position.z = (down ? 1 : -1) * RS * Math.sin(0.39); s.labs[i].el.style.marginTop = down ? '24px' : '0';         // 北極の近くでは、名札を南のふちの下へ
    c.g.setRotationFromMatrix(M4.makeBasis(E3, U3, N3));
  }));
}
function drawParts(parts) {
  sysG.forEach((s, k) => { const P = s.tg.attributes.position; let n = 0, m = 0;
    for (const p of parts) { if (p.k !== k || m >= NQ) continue; const t = p.tr, L = t.length; if (L < 2) continue;
      for (let i = Math.max(1, L - NT); i < L; i++) { P.setXYZ(n++, ...surf(t[i - 1][0], t[i - 1][1], 0.03)); P.setXYZ(n++, ...surf(t[i][0], t[i][1], 0.03)); }
      const q = surf(p.x, p.y, 0.05), dx = p.vx, dz = -p.vy, l = Math.hypot(dx, dz) || 1; E3.set(q[0], q[1], q[2]); U3.set(dx / l, 0, dz / l); U3.addScaledVector(E3, -U3.dot(E3) / E3.lengthSq()).normalize();
      s.inst.setMatrixAt(m++, M4.compose(E3, Q4.setFromUnitVectors(UP, U3), S3)); }
    P.needsUpdate = true; s.tg.setDrawRange(0, n); s.copies.forEach(c => { c.h.count = m; }); s.inst.instanceMatrix.needsUpdate = true; });
}

// ---- ③ 地上の風（上の図と同じ式 uvw。色は循環の色：橙＝ハドレー、緑＝フェレル、青＝極） ----
const winds = new THREE.Group(); gRot.add(winds);
const BELT = [[75, 0x38bdf8, '極偏東風', '#0369a1'], [45, 0x22c55e, '偏西風', '#15803d'], [15, 0xfb923c, '北東貿易風', '#c2410c'], [-15, 0xfb923c, '南東貿易風', '#c2410c'], [-45, 0x22c55e, '偏西風', '#15803d'], [-75, 0x38bdf8, '極偏東風', '#0369a1']];
const aG = arrowGeo(0.055, 0.17, 0.32);
const belts = BELT.map(([la, col, name, tc]) => { const n = Math.abs(la) > 60 ? 6 : 12, m = new THREE.InstancedMesh(aG, new THREE.MeshLambertMaterial({ color: col, emissive: col, emissiveIntensity: 0.25, transparent: true }), n); m.frustumCulled = false; winds.add(m);
  const l = tint(v.label(name, [0, 0, 0]), tc); return { la, w: C.uvw(la), n, m, l }; });
function drawWinds(t, sel) {
  belts.forEach(b => { const a = b.la * R, on = sel === b.la, sc = on ? 1.75 : 1.35;
    for (let i = 0; i < b.n; i++) { const lo = i * 360 / b.n + t * 6 * b.w[0], q = lo * R;
      E3.set(Math.cos(q), 0, -Math.sin(q)); N3.set(-Math.sin(a) * Math.sin(q), Math.cos(a), -Math.sin(a) * Math.cos(q)); U3.copy(E3).multiplyScalar(b.w[0]).addScaledVector(N3, b.w[1]).normalize();
      b.m.setMatrixAt(i, M4.compose(lonlat(lo, b.la, RE * 1.04), Q4.setFromUnitVectors(UP, U3), S3.setScalar(sc))); }
    S3.set(1, 1, 1); b.m.instanceMatrix.needsUpdate = true; b.m.material.opacity = sel === null || on ? 1 : 0.62; });
}
const mg = new THREE.BufferGeometry(); mg.setAttribute('position', new THREE.BufferAttribute(new Float32Array(170 * 6), 3));                 // 上の図の細かい空気の粒
const mots = new THREE.LineSegments(mg, new THREE.LineBasicMaterial({ color: 0x334155, transparent: true, opacity: 0.55 })); mots.frustumCulled = false; winds.add(mots);
function drawMots(mp) { const P = mg.attributes.position; mp.slice(0, 170).forEach((p, i) => { const w = C.uvw(p.la), c = Math.max(0.15, Math.cos(p.la * R)), lo = p.lx * 360; const a = lonlat(lo - w[0] * 5 / c, p.la - w[1] * 4, RE * 1.012), b = lonlat(lo, p.la, RE * 1.012); P.setXYZ(i * 2, a.x, a.y, a.z); P.setXYZ(i * 2 + 1, b.x, b.y, b.z); }); P.needsUpdate = true; }

// ---- ③ 大気の3つの循環（上の図の断面と同じ形・同じ向き）。見ている側の左右のふちに、いつも断面が見えるように置く ----
const cells = new THREE.Group(); gCam.add(cells);
const CELL = [[15, -1, 0xfb923c, 'ハドレー循環'], [45, 1, 0x22c55e, 'フェレル循環'], [75, -1, 0x38bdf8, '極循環']], HU = RE / 170;
const cpt = (hs, c0, t) => { const la = hs * (c0 + 12 * Math.cos(t)) * R, r = RE + (28 + 19 * Math.sin(t)) * HU; return new THREE.Vector3(r * Math.cos(la), r * Math.sin(la), 0); };
const cmat = CELL.map(c => flat(c[2], { transparent: true })), bmat = flat(0xffffff);
const cballs = new THREE.InstancedMesh(new THREE.SphereGeometry(0.11, 10, 8), bmat, 48); cballs.frustumCulled = false; cells.add(cballs);
[0, PI].forEach(ry => { const g = new THREE.Group(); g.rotation.y = ry; cells.add(g);
  const air = add(g, new THREE.RingGeometry(RE, RE + 56 * HU, 48, 1, -PI / 2, PI), flat(0x7dd3fc, { transparent: true, opacity: 0.16, side: THREE.DoubleSide, depthWrite: false })); air.renderOrder = 1;
  [1, -1].forEach(hs => CELL.forEach((c, ci) => { const p = []; for (let i = 0; i < 40; i++) p.push(cpt(hs, c[0], i / 40 * 2 * PI));
    add(g, new THREE.TubeGeometry(new THREE.CatmullRomCurve3(p, true), 60, 0.05, 7, true), cmat[ci]);
    [PI / 2, 3 * PI / 2, 0, PI].forEach(t => { const a = cpt(hs, c[0], t), b = cpt(hs, c[0], t + c[1] * 0.12), h = add(g, new THREE.ConeGeometry(0.16, 0.38, 12), cmat[ci]); h.position.copy(a); h.quaternion.setFromUnitVectors(UP, b.sub(a).normalize()); }); })); });
function drawCells(ph) { let n = 0; for (const s of [1, -1]) for (const hs of [1, -1]) CELL.forEach(c => { for (let k = 0; k < 4; k++) { const q = cpt(hs, c[0], c[1] * ph * 2 * PI + k * PI / 2); q.x *= s; cballs.setMatrixAt(n++, M4.makeTranslation(q.x, q.y, q.z)); } }); cballs.instanceMatrix.needsUpdate = true; }
const lCell = CELL.map((c, i) => { const la = [15, 45, 66][i] * R, r = RE + 56 * HU + 0.1, l = tint(v.label(SM ? c[3].replace('ー循環', 'ー').replace('ル循環', 'ル') : c[3], [0, 0, 0], { obj: anchor(cells, r * Math.cos(la), r * Math.sin(la), 0) }), ['#c2410c', '#15803d', '#0369a1'][i]); l.el.style.marginLeft = (SM ? [26, 24, 20] : [46, 46, 34])[i] + 'px'; l.el.style.marginTop = '8px'; return l; });

// ==== 視点（外から＝止まった視点／いっしょに回る視点） ====
let frame = 0, ea = 0, base = 0, lastMode = -1, lastLat = null, liveUntil = performance.now() + 600, snap = null;
const btns = [...$('camRow3d').querySelectorAll('button')];
btns.forEach(b => b.addEventListener('click', () => { const f = b.dataset.v === 'rot' ? 1 : 0; if (f && !frame) base = ea; if (!f && frame) ea = base; frame = f; liveUntil = Math.max(liveUntil, performance.now() + 400); }));
// 動きを減らす設定の端末では、上の図を操作したときだけ動かす（玉を投げたときは、ふちに届くまで）
if (RM) for (const e of ['input', 'change', 'click', 'pointerdown', 'pointermove']) (document.querySelector('.panel') || document).addEventListener(e, () => { liveUntil = performance.now() + (snap && snap.mode === 0 ? 2000 / C.vb() + 400 : 400); });
const hud = $('hud3d'); hud.style.display = '';
if (SM) { hud.style.fontSize = '11px'; hud.style.padding = '3px 6px'; hud.style.left = hud.style.top = '6px'; }
let hk = ''; const setHud = h => { if (h !== hk) { hk = h; hud.innerHTML = h; } };
const wp = new THREE.Vector3(), front = p => p.dot(wp.copy(camera.position).sub(p)) > 0, tmp = new THREE.Vector3();   // 地球の裏側の名札をかくす
const small = s => '<br><span style="font-size:11.5px;color:#475569">' + s + '</span>';
const DISK = { out: 18, rot: 18, top: 19.5, ph: 0.62 }, EARTH = { out: 19.5, rot: 19.5, top: 20, ph: 0.3 };

v.onFrame((t, dt) => {
  const live = !RM || performance.now() < liveUntil || !snap, s = live ? (snap = C.st()) : snap, m = s.mode, disk = m === 0;
  if (m !== lastMode) {
    dRot.visible = dFix.visible = disk; gRot.visible = gFix.visible = gCam.visible = !disk; winds.visible = cells.visible = m === 2; v.sun.castShadow = disk;
    sysG.forEach(q => q.copies.forEach(c => { c.g.visible = m === 1; })); lastLat = null;
    [lThrow, lCatch, lAng, lPost, lN, lS, lLat, ...belts.map(b => b.l), ...lCell, ...sysG.flatMap(q => q.labs)].forEach(l => { l.show = false; });
    if (disk) v.sun.position.set(-10, 26, 14);
    scene.background.set(disk ? 0xe6edf4 : 0x0d1628); const D = disk ? DISK : EARTH; for (const k of ['out', 'rot', 'top']) { v.views[k].dist = D[k] * (disk ? 1 : SM ? 0.98 : m === 2 ? 1.17 : 1); if (k !== 'top') v.views[k].ph = D.ph; }
    if (SM) shift(m === 2 ? -0.1 : 0, disk ? 0.125 : 0.115); else shift(m === 2 ? 0.02 : 0.05, 0.05);
    const on = btns.find(b => b.classList.contains('on')); v.setView(on ? on.dataset.v : 'out', lastMode < 0); if (lastMode < 0 && !RM) { v.cam.dist *= 1.4; v.cam.th -= 0.6; }   // 出だしだけ、カメラがゆっくり寄る
    if (!disk && lastMode < 1) ea = base = v.goal.th - 175 * R;                    // はじめに日本のあたりが正面に来る向き
    lastMode = m;
  }
  if (!disk && !RM) ea += dt * 2 * PI / 16;                                        // 地球は1日を16秒に早回し
  rotG.rotation.y = disk ? (frame ? 0 : s.ang) : (frame ? base : ea); fixG.rotation.y = frame ? (disk ? -s.ang : base - ea) : 0;
  scene.updateMatrixWorld();

  if (disk) {
    const th = s.throws, om = C.om(), rpm = +$('rpm').value, vb = C.vb(), dv = Math.abs(om) / vb, sg = Math.sign(om), last = th[th.length - 1];
    if (live) for (let i = 0; i < 3; i++) { const x = th[th.length - 1 - i]; trF[i].visible = trR[i].visible = !!x && x.pts.length > 1; if (!trF[i].visible) continue;
      setTrail(trF[i], x.pts, 0); setTrail(trR[i], x.pts, 2); trF[i].material.opacity = (i ? 0.22 : 0.85) * (frame ? 0.35 : 1); trR[i].material.opacity = i ? 0.28 : 1; }
    ballF.visible = !!last && !frame; ballR.visible = !!last && !!frame;
    if (last && live) { const q = last.pts[last.pts.length - 1]; ballF.position.set(q[0] * RE, 0.3, -q[1] * RE); ballR.position.set(q[2] * RE, 0.3, -q[3] * RE); }
    const arc = !!frame && !!last && last.done && dv > 0.02; arcR.visible = arc; lAng.show = arc; aim.visible = !!frame;
    if (arc) { arcR.userData.set(40, i => { const a = PI / 2 - sg * dv * i / 39; return [RE * 0.66 * Math.cos(a), -RE * 0.66 * Math.sin(a)]; }); const a = PI / 2 - sg * dv / 2; aAng.position.set(RE * 0.8 * Math.cos(a), 0.1, -RE * 0.8 * Math.sin(a)); lAng.set(Math.round(dv / R) + '°'); }
    const P = last ? last.pts : [], fl = !!frame && last && !last.done && P.length > 3 && !!sg; force.visible = fl;
    if (fl) { const q = P[P.length - 1], p0 = P[P.length - 3], vx = q[2] - p0[2], vy = q[3] - p0[3], l = Math.hypot(vx, vy) || 1; U3.set(vy / l * sg, 0, vx / l * sg); force.quaternion.setFromUnitVectors(UP, U3); force.position.copy(ballR.position).addScaledVector(U3, 1); }   // 進む向きの右（反時計回りのとき）
    if (sg !== spinS) buildSpin(sg); spin.visible = !frame;
    lThrow.show = lCatch.show = true; lPost.show = !SM && !frame && v.cam.ph < 1.1;
    const side = sg > 0 ? '右' : '左', deg = Math.round(dv / R) + '°';
    setHud((frame ? '円盤の上から：玉は <b>' + (sg ? side + 'へ ' + deg : 'まっすぐ') + '</b>' : '外から：玉は <b>まっすぐ</b> 進む')
      + small(rpm ? '1分間に' + rpm + '回転・' + (sg > 0 ? '反時計回り' : '時計回り') + '（' + (sg > 0 ? '北' : '南') + '半球と同じ）' : '円盤は止まっている')
      + (SM ? '' : small('ふちまで ' + (1 / vb).toFixed(2) + '秒' + (sg ? '（その間に円盤は ' + deg + ' 回る）' : '')) + small(frame ? '赤＝円盤の上に残る玉の跡、紫＝コリオリの力の向き' : '灰色＝玉の通り道、赤＝円盤の上に残る跡')));
    return;
  }

  const lat = s.lat, cd = v.cam.th / R, top = v.cam.ph > 1.1;
  if (lat !== lastLat) { lastLat = lat; const c = Math.max(0.01, Math.cos(lat * R)) * RE * 1.006;
    latC.geometry.dispose(); latC.geometry = new THREE.TorusGeometry(c, 0.06, 8, 96); latC.position.y = Math.sin(lat * R) * RE * 1.006; lLat.set(lat ? C.latName(lat) : '赤道'); if (m === 1) { placeSys(lat); const p = Math.max(-0.95, Math.min(0.95, lat * R * 0.85)); v.views.out.ph = v.views.rot.ph = p; if (!top) v.goal.ph = p; } }   // ②は、選んだ緯度が見やすい高さへカメラを動かす
  v.sun.position.copy(camera.position).add(wp.set(0, 9, 0));                     // 地球儀は、見ている側から照らす（昼と夜の図ではないため）
  gCam.rotation.y = v.cam.th; lN.show = !top && v.cam.ph > -0.2 && m !== 2; lS.show = m === 1 && v.cam.ph < -0.2;
  const hi = Math.abs(lat) > 60; tmp.copy(lonlat(cd + (hi ? 88 : 42), lat, RE * 1.03)); lLat.at(tmp.x, tmp.y, tmp.z); lLat.show = front(tmp) && !(m === 2 && hi); lLat.el.style.marginLeft = hi ? '56px' : '0'; if (Math.abs(lat) >= 50 && m === 1) lN.show = lS.show = false;
  if (m === 1) {
    if (live) drawParts(s.parts);
    sysG.forEach(q => q.labs.forEach((l, i) => { l.a.getWorldPosition(tmp); l.show = q.copies[i].on && tmp.dot(wp.copy(camera.position).sub(tmp)) > 12; }));
    const f = C.fval(lat), ws = +$('ws').value, dir = lat === 0 ? '' : ((lat > 0) ? '反時計回り' : '時計回り'), dirH = lat === 0 ? '' : ((lat > 0) ? '時計回り' : '反時計回り');
    setHud('f＝<b>' + C.sci(f, 2) + '</b> /s（' + (lat ? C.latName(lat) : '赤道') + '）' + (lat === 0 ? small('風はまっすぐ吹きこみ、まっすぐ吹き出す') : small('低気圧へは ' + dir + ' に吹きこむ') + (SM ? '' : small('高気圧からは ' + dirH + ' に吹き出す')))
      + (SM ? '' : small('風速' + ws + ' m/sの空気1 kgにはたらく力 ' + C.sci(Math.abs(f * ws), 2) + ' N')));
  } else {
    const a = Math.abs(lat), sel = a < 5 || a === 30 || a === 60 ? null : Math.sign(lat) * (a < 30 ? 15 : a < 60 ? 45 : 75), ci = a === 30 || a === 60 ? -1 : a < 30 ? 0 : a < 60 ? 1 : 2;
    drawWinds(RM ? 0 : t, sel); if (live) { drawMots(s.mparts); drawCells(s.phase); }
    cells.visible = !top; cmat.forEach((q, i) => { q.opacity = ci < 0 || i === ci ? 1 : 0.55; }); lCell.forEach(l => { l.show = !top; });
    belts.forEach(b => { tmp.copy(lonlat(cd - 38, b.la, RE * 1.05)); b.l.at(tmp.x, tmp.y, tmp.z); b.l.show = front(tmp); });
    const b = C.band(lat); setHud(C.latName(lat) + '：<b style="font-size:14px">' + b[0] + '</b>' + small(b[1] + (SM ? '' : '・' + b[2])) + (SM ? '' : small(top ? '矢印＝地上の風' : '矢印＝地上の風、左右のふちの輪＝3つの循環')));
  }
});

// ---- 保険：速くスクロールしたとき、共通部品の「見えているか」の判定が古いままで絵が止まることがある。見えているのに描かれていなければ、ここから描く ----
{ let vis = true, n = 0, seen = -1; v.onFrame(() => { n++; });
  new IntersectionObserver(es => { vis = es[es.length - 1].isIntersecting; }).observe(v.el);
  (function watch(now) { requestAnimationFrame(watch); if (vis && n === seen) { try { v.step(now); } catch (e) { window.__err = String(e && e.stack || e); } } seen = n; })(performance.now()); }
