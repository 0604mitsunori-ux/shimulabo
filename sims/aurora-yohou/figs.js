// オーロラ：解説の3D図解（①磁力線にそって極のまわりへ・荒れるほど輪が広がる ②北海道からは高い所の赤い光だけが見える）
import { THREE, figure, add, mat } from '../../assets/three/fig3d.js';
import { earth, sunBall, person } from '../../assets/three/kit3d.js';
const R = Math.random, D2R = Math.PI / 180, cl = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x)), V = (x, y, z = 0) => new THREE.Vector3(x, y, z);
const EDGE = kp => 66 - 2 * kp;                                                     // オーロラの低い方のふち（磁気の緯度・NOAAの目安）
// 緯度・経度 → 地球の模型の表面の向き（kit3d の earth の絵と同じ合わせ方）
const dir = (lat, lon) => { const u = (lon + 180) / 360 * Math.PI * 2, v = (90 - lat) * D2R; return V(-Math.cos(u) * Math.sin(v), Math.cos(v), Math.sin(u) * Math.sin(v)); };

figure('fig3d-1', {
  bg: 0x070d1c, size: 6, fov: 30, hemi: 0.75, sunI: 0, swing: 0.06, phMin: 0, shadows: false, auto: 8, cam: { tgt: [0.3, 0, 0], dist: 15, th: 0.22, ph: 0.3 },
  steps: [
    { b: '太陽の風', note: '太陽からは、電気をおびた小さな粒がいつも飛んできます。地球の磁石の力（磁場）が、たてのように受け流します。', cam: { tgt: [0.3, 0, 0], dist: 15, th: 0.22, ph: 0.3 } },
    { b: '極へおりる', note: '夜の側にたまった粒が、磁力線にそって北極と南極のまわりへおりてきます。空気にぶつかった所が、輪の形に光ります。', cam: { tgt: [0.7, 0.35, 0], dist: 7.4, th: 0.5, ph: 0.62 } },
    { b: '荒れた夜', note: '地磁気が大きく荒れる（Kpの数字が大きい）と、光る輪が低い緯度まで広がります。輪が北海道に近づくので、北の空に見えることがあります。', cam: { tgt: [0.7, 0.35, 0], dist: 7.4, th: 0.62, ph: 0.62 } },
  ],
  build(s) {
    const key = new THREE.DirectionalLight(0xfff0d0, 2.6); key.position.set(-10, 1.5, 3); s.scene.add(key);
    const st = new Float32Array(900); for (let i = 0; i < 300; i++) { const p = V(R() - 0.5, R() - 0.5, R() - 0.5).normalize().multiplyScalar(60); st.set([p.x, p.y, p.z], i * 3); } const sg = new THREE.BufferGeometry(); sg.setAttribute('position', new THREE.BufferAttribute(st, 3)); s.scene.add(new THREE.Points(sg, new THREE.PointsMaterial({ color: 0xcfd8ee, size: 0.16 })));
    const g = new THREE.Group(), e = earth({ r: 1 }); g.add(e); s.scene.add(g);
    // 磁石の極を真上に向け、北海道を夜の側（右の手前）に置く
    const mp = dir(80.6, -72.6), hk = dir(43.4, 142.5), q1 = new THREE.Quaternion().setFromUnitVectors(mp, V(0, 1, 0)), h1 = hk.clone().applyQuaternion(q1), az = Math.atan2(h1.z, h1.x), q2 = new THREE.Quaternion().setFromAxisAngle(V(0, 1, 0), az - 0.75); g.quaternion.copy(q2.multiply(q1));
    const H = hk.clone().applyQuaternion(g.quaternion), pin = add(s, new THREE.SphereGeometry(0.035, 16, 12), new THREE.MeshBasicMaterial({ color: 0xffd23f, toneMapped: false }), H.clone().multiplyScalar(1.02).toArray()); pin.castShadow = false;
    const sun = sunBall({ r: 0.7 }); sun.position.set(-6.6, 0.4, 0); s.scene.add(sun);
    // 磁力線：太陽の側はおされて縮み、夜の側はのびる（模式）
    const W = (p) => { if (p.x < 0) { const r = Math.min(1, Math.max(0, (Math.hypot(p.x, p.y, p.z) - 1) / 3)); p.x *= 1 - 0.5 * r; } else { const r = Math.max(0, p.x - 1); p.x += r * r * 0.14; p.y *= 1 - Math.min(0.35, r * 0.05); } return p; };
    const fp = (lat, ph, u, out) => { const L = 1.02 / Math.pow(Math.cos(lat * D2R), 2), a = lat * D2R * u, r = L * Math.pow(Math.cos(a), 2); return W(out.set(r * Math.cos(a) * Math.cos(ph), r * Math.sin(a), r * Math.cos(a) * Math.sin(ph))); };
    const lm = new THREE.LineBasicMaterial({ color: 0x9cc6ff, transparent: true, opacity: 0.55 }), lines = []; const p = V(0, 0);
    for (let i = 0; i < 12; i++) { const ge = new THREE.BufferGeometry(); ge.setAttribute('position', new THREE.BufferAttribute(new Float32Array(61 * 3), 3)); const l = new THREE.Line(ge, lm); l.frustumCulled = false; s.scene.add(l); lines.push({ l, ph: i / 12 * Math.PI * 2 + 0.26 }); }
    // 太陽の風（黄）：磁場にぶつかって、外側をまわって流れる
    const M = new THREE.Matrix4(), nw = 260, wind = new THREE.InstancedMesh(new THREE.SphereGeometry(0.035, 8, 6), new THREE.MeshBasicMaterial({ color: 0xffd76a, toneMapped: false }), nw), B = Array.from({ length: nw }, () => ({ a: R() * 6.283, b: Math.sqrt(R()) * 3.4 + 0.1, u: R() })); wind.frustumCulled = false; s.scene.add(wind);
    // 磁力線にそっておりる粒（水色）
    const nd = 200, down = new THREE.InstancedMesh(new THREE.SphereGeometry(0.024, 8, 6), new THREE.MeshBasicMaterial({ color: 0x9ff3ff, toneMapped: false }), nd), Dn = Array.from({ length: nd }, (_, i) => ({ a: (R() + R() - 1) * 1.9, u: R(), s: i % 5 === 0 ? -1 : 1, d: (R() - 0.5) * 3 })); down.frustumCulled = false; s.scene.add(down);
    // 光る輪（下が緑・上が赤）。高さは大きく強調
    const N = 144, lv = [[1.012, 0, 0, 0, 6], [1.014, 0.08, 0.75, 0.4, 2.5], [1.03, 0.2, 1.25, 0.62, 0], [1.085, 0.35, 0.5, 0.35, 0], [1.13, 0.6, 0.1, 0.16, 0], [1.2, 0, 0, 0, 0]], mk = sg => { const ge = new THREE.BufferGeometry(), n = (N + 1) * lv.length, id = []; ge.setAttribute('position', new THREE.BufferAttribute(new Float32Array(n * 3), 3)); ge.setAttribute('color', new THREE.BufferAttribute(new Float32Array(n * 3), 3)); for (let i = 0; i < N; i++) for (let j = 0; j < lv.length - 1; j++) { const a = i * lv.length + j, b = a + lv.length; id.push(a, b, a + 1, b, b + 1, a + 1); } ge.setIndex(id); const m = new THREE.Mesh(ge, new THREE.MeshBasicMaterial({ vertexColors: true, transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, side: THREE.DoubleSide, toneMapped: false })); m.frustumCulled = false; s.scene.add(m); return { ge, sg }; }, rings = [mk(1), mk(-1)];
    s.label('太陽', [-6.6, 1.3, 0], { dk: true }); const lw = s.label('太陽の風', [-3.9, -1.9, 0], { dk: true }), lf = s.label('地球の磁場', [2.3, 2.15, 0]), lr = s.label('光る輪', [0, 1.35, 0], { acc: true }), lh = s.label('北海道', H.clone().multiplyScalar(1.03).add(V(0.34, -0.36, 0.1)).toArray(), { pri: 2 }), lk = s.label('', [2.2, 1.9, 0], { pri: 3 }), ld = s.label('磁力線にそっておりる', [2.3, 0.95, 0.6], { dk: true });
    let kp = 2, b = 0, last = -1;
    return (t, dt) => {
      const i = s.step, k = Math.min(1, dt * 1.6 + (dt ? 0 : 1)); kp += ((i === 2 ? 9 : 2) - kp) * k; b += ((i === 0 ? 0.35 : i === 1 ? 0.95 : 1.25) - b) * k; const lat = EDGE(kp);
      if (Math.abs(lat - last) > 0.05) { last = lat; for (const o of lines) { const a = o.l.geometry.attributes.position; for (let j = 0; j <= 60; j++) { fp(lat, o.ph, j / 30 - 1, p); a.setXYZ(j, p.x, p.y, p.z); } a.needsUpdate = true; } }
      lm.opacity = i === 0 ? 0.95 : 0.6;
      const nn = i === 2 ? nw : 170; wind.count = nn; for (let j = 0; j < nn; j++) { const o = B[j], u = (o.u + t * (i === 2 ? 0.14 : 0.085)) % 1, x = -6 + u * 14, m = Math.max(0, x + 3.5) * 2.6, r = Math.sqrt(o.b * o.b * 0.8 + m); let z = Math.min(1, u * 12, (1 - u) * 6); if (i) z = r * Math.sin(o.a) > 0.6 ? 0.0001 : z * 0.6; M.makeScale(z, z, z); M.setPosition(x, r * Math.cos(o.a), r * Math.sin(o.a)); wind.setMatrixAt(j, M); } wind.instanceMatrix.needsUpdate = true;
      down.visible = i > 0; if (i) { const n2 = i === 2 ? nd : 120; down.count = n2; for (let j = 0; j < n2; j++) { const o = Dn[j], u = (o.u + t * 0.16) % 1, w = 0.12 + 0.88 * u; fp(lat + o.d, o.a, w * o.s, p); const z = Math.min(1, u * 8) * (0.7 + 0.5 * u); M.makeScale(z, z, z); M.setPosition(p); down.setMatrixAt(j, M); } down.instanceMatrix.needsUpdate = true; }
      for (const o of rings) { const P = o.ge.attributes.position, C = o.ge.attributes.color; for (let j = 0; j <= N; j++) { const a = j / N * Math.PI * 2, wv = Math.sin(a * 9 + t * 0.9) * 0.9 + Math.sin(a * 17 - t * 1.3) * 0.5, th = (90 - lat - wv * 0.7) * D2R, night = 0.62 + 0.38 * Math.cos(a - 0.7), ray = 0.75 + 0.35 * Math.sin(a * 40 + t * 2 + wv), f = b * night * ray; lv.forEach((q, m) => { const r = q[0] + (m > 2 ? (b - 0.9) * 0.03 * m : 0), id = j * lv.length + m, tq = th - q[4] * D2R; P.setXYZ(id, r * Math.sin(tq) * Math.cos(a), o.sg * r * Math.cos(tq), r * Math.sin(tq) * Math.sin(a)); C.setXYZ(id, q[1] * f * (m > 2 ? 1.4 : 1), q[2] * f, q[3] * f); }); } P.needsUpdate = C.needsUpdate = true; }
      lw.show = lf.show = i === 0; lr.show = i > 0; ld.show = i === 1; lh.show = i > 0; lk.show = i === 2; lk.set('Kp ' + Math.round(kp)); const th = (90 - lat) * D2R; lr.at(-Math.sin(th) * 0.55, Math.cos(th) * 1.05 + 0.16, 0.2);
    };
  },
});

// ② 地球の丸みと高さは同じ縮尺（100km＝1）。Kp8 のときの、北海道から約1,600km先のオーロラ
figure('fig3d-2', {
  bg: 0x060b18, size: 12, fov: 30, hemi: 0.9, sunI: 0.5, swing: 0.09, phMin: -0.05, shadows: false, auto: 8, cam: { tgt: [6.2, 3.3, 0], dist: 15.5, th: -0.55, ph: 0.12 },
  steps: [
    { b: '真下で見る', note: 'オーロラの真下では、緑の光も、その上の赤い光も見えます。色のちがいは、光る高さのちがいです。', cam: { tgt: [6.2, 3.3, 0], dist: 15.5, th: -0.55, ph: 0.12 } },
    { b: '北海道で見る', note: '地球は丸いので、遠くのオーロラの低い所は地平線の下にかくれます。残るのは高い所の赤い光。それが、北の地平線の近くに見えます。', cam: { tgt: [0.9, 1.9, 0], dist: 25.5, th: -0.1, ph: 0.08 } },
  ],
  build(s) {
    const E = 63.71, a = 7.2 * D2R, C = V(0, -E + 0.5), on = (ang, h, z = 0) => V(C.x + (E + h) * Math.sin(ang), C.y + (E + h) * Math.cos(ang), z);
    // 地球を切った形
    const sh = new THREE.Shape(), A = 11.5 * D2R; for (let i = 0; i <= 80; i++) { const p = on(-A + 2 * A * i / 80, 0); i ? sh.lineTo(p.x, p.y) : sh.moveTo(p.x, p.y); } sh.lineTo(13, -5.5); sh.lineTo(-13, -5.5); const g = new THREE.ExtrudeGeometry(sh, { depth: 9, bevelEnabled: false }); g.translate(0, 0, -6);
    add(s, g, [mat(0x2a4a63, { roughness: 1 }), mat(0x1f5a7d, { roughness: 0.9 })]).castShadow = false;
    const ld = (ang, w, z, c) => { const p = on(ang, 0.02, z), m = add(s, new THREE.SphereGeometry(1, 30, 12), mat(c, { roughness: 1 }), p.toArray()); m.scale.set(w, 0.12, 1.3); m.castShadow = false; }; ld(-a - 0.012, 1.5, 0.4, 0x4f7a4e); ld(a + 0.02, 2.4, 0.2, 0x7d8f92);
    const st = new Float32Array(600); for (let i = 0; i < 200; i++) st.set([(R() - 0.5) * 70, R() * 26 - 2, -22 - R() * 8], i * 3); const sg = new THREE.BufferGeometry(); sg.setAttribute('position', new THREE.BufferAttribute(st, 3)); s.scene.add(new THREE.Points(sg, new THREE.PointsMaterial({ color: 0xcfd8ee, size: 0.14 })));
    // 人（大きさは強調）
    const m1 = person({ h: 0.95, shirt: 0xf2c14e }); m1.position.copy(on(-a, 0.12, 0.9)); m1.rotation.y = 1.4; s.scene.add(m1); const m2 = person({ h: 0.95, shirt: 0xe07a5f }); m2.position.copy(on(a - 0.03, 0.1, 1.6)); m2.rotation.y = 0.5; s.scene.add(m2);
    // カーテン：下のふち 120km、緑は400kmくらいまで、赤は300kmより上
    const NX = 90, NY = 26, cur = [-1.9, -0.6, 0.8].map((z0, q) => { const ge = new THREE.PlaneGeometry(1, 1, NX, NY), n = ge.attributes.position.count; ge.setAttribute('color', new THREE.BufferAttribute(new Float32Array(n * 3), 3)); const m = new THREE.Mesh(ge, new THREE.MeshBasicMaterial({ vertexColors: true, transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, side: THREE.DoubleSide, toneMapped: false })); m.frustumCulled = false; s.scene.add(m); return { ge, z0, q }; });
    const hz = on(-a, 0.35, 0), dx = Math.cos(a), dy = Math.sin(a), yAt = x => hz.y + (x - hz.x) * dy / dx;                       // 北海道から見た地平線の線
    const L = 17.6, sight = new THREE.Mesh(new THREE.CylinderGeometry(0.045, 0.045, L, 8), new THREE.MeshBasicMaterial({ color: 0xffe08a, toneMapped: false, transparent: true })); sight.position.set(hz.x + dx * L / 2, hz.y + dy * L / 2, 0.9); sight.rotation.z = a - Math.PI / 2; s.scene.add(sight);
    const eye = new THREE.InstancedMesh(new THREE.SphereGeometry(0.1, 10, 8), new THREE.MeshBasicMaterial({ color: 0xff7a66, toneMapped: false }), 48), M = new THREE.Matrix4(); eye.frustumCulled = false; s.scene.add(eye);
    const tick = (h, c) => { const p = on(a, h, 2.2), q = on(a + 0.05, h, 2.2), m = new THREE.Mesh(new THREE.CylinderGeometry(0.03, 0.03, p.distanceTo(q), 6), new THREE.MeshBasicMaterial({ color: c, toneMapped: false })); m.position.copy(p).lerp(q, 0.5); m.quaternion.setFromUnitVectors(V(0, 1, 0), q.clone().sub(p).normalize()); s.scene.add(m); };
    const lr = s.label('赤：約300kmより上', on(a - 0.004, 5.2, 1).toArray(), { acc: true }), lg = s.label('緑：約120kmから', on(a - 0.004, 1.9, 1).toArray(), { pri: 1 });
    const l1 = s.label('北海道', on(-a, 1.35, 0.9).toArray(), { pri: 3 }), l2 = s.label('高い所の赤い光が見える', [1.2, 4.6, 0.9], { acc: true }), l3 = s.label('地平線のかげ', on(a, 0.5, 2).toArray(), { dk: true, pri: 2 }), l4 = s.label('地平線', [0.2, yAt(0) - 1.0, 0.9], { dk: true });
    let k = 0; const v = V(0, 0), P = V(0, 0);
    return (t, dt) => {
      const i = s.step; k += ((i ? 1 : 0) - k) * Math.min(1, dt * 1.7 + (dt ? 0 : 1));
      for (const c of cur) { const pos = c.ge.attributes.position, col = c.ge.attributes.color; let n = 0; for (let y = 0; y <= NY; y++) { const h = 7.2 - (7.2 - 1.2) * y / NY; for (let x = 0; x <= NX; x++, n++) { const u = x / NX, z = (u - 0.5) * 8 - 1.6, w = Math.sin(u * 9 + t * 0.5 + c.q * 2) * 0.35 + Math.sin(u * 21 - t * 0.7 + c.q) * 0.14, ang = a + (c.z0 + w) / E; on(ang, h, z, 0); v.set(C.x + (E + h) * Math.sin(ang), C.y + (E + h) * Math.cos(ang), z); pos.setXYZ(n, v.x, v.y, v.z); const ray = 0.6 + 0.4 * Math.sin(u * 60 + Math.sin(u * 17 + t * 0.6) * 3 + c.q), g1 = cl((h - 1.1) * 5) * Math.exp(-Math.max(0, h - 1.5) / 0.75), r1 = cl((h - 2.7) / 1) * cl((7.2 - h) / 3), hid = v.y < yAt(v.x) ? 1 - 0.93 * k : 1, ed = Math.min(1, u * 8, (1 - u) * 8), f = 0.42 * ray * hid * ed; col.setXYZ(n, (g1 * 0.12 + r1 * 1.25) * f, (g1 * 1.15 + r1 * 0.12) * f, (g1 * 0.45 + r1 * 0.2) * f); } } pos.needsUpdate = col.needsUpdate = true; }
      sight.visible = k > 0.05; sight.material.opacity = k; eye.visible = k > 0.4; if (eye.visible) { for (let j = 0; j < 48; j++) { const u = (j / 48 + t * 0.09) % 1, r = j % 3, h = 3.2 + r * 1.1; P.copy(on(a, h, 0.9)).lerp(v.set(hz.x + 0.05, hz.y + 0.62, 0.9), u); const z = Math.min(1, u * 9, (1 - u) * 9); M.makeScale(z, z, z); M.setPosition(P); eye.setMatrixAt(j, M); } eye.instanceMatrix.needsUpdate = true; }
      m2.visible = k < 0.6; lr.show = lg.show = i === 0; l1.show = l2.show = l3.show = l4.show = i === 1;
    };
  },
});
