// 天気と気温：解説の3D図解。日光→地面→空気の順にあたたまる（晴れとくもりをならべて、時こくを動かす）
import { THREE, figure, add, mat } from '../../assets/three/fig3d.js';
import { sunBall, thermo, tree } from '../../assets/three/kit3d.js';
const R = Math.random, cl = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x)), V = (x, y, z = 0) => new THREE.Vector3(x, y, z);
const fday = t => t <= 14 ? (1 - Math.cos(Math.PI * (t - 6) / 8)) / 2 : 0.5 + 0.5 * Math.cos(Math.PI * (t - 14) / 10);     // ページの計算と同じ（6時に最低・14時に最高）
const WX = [{ nm: '晴れ', lo: 12, amp: 11, k: 1 }, { nm: 'くもり', lo: 14, amp: 4, k: 0.24 }], sunI = t => Math.max(0, Math.sin(Math.PI * (t - 6) / 12));
const hm = t => (t === 12 ? '正午' : (t < 12 ? '午前' + Math.floor(t) : '午後' + Math.floor(t - 12)) + '時' + (t % 1 ? '30分' : ''));
figure('fig3d-1', {
  bg: 0xcfe5f1, size: 7, fov: 30, hemi: 1.4, sunI: 1.6, swing: 0.06, phMin: 0, cam: { tgt: [0, 1.75, 0], dist: 13.6, th: 0.0, ph: 0.2 },
  ctl: [{ id: 't', label: '時こく', min: 6, max: 18, step: 0.5, val: 12, fmt: hm }],
  build(s) {
    const white = mat(0xfbfbf7, { roughness: 0.7, emissive: 0xffffff, emissiveIntensity: 0.16 }), cool = new THREE.Color(0x8d9a6a), hot = new THREE.Color(0xf0692e), soil = new THREE.Color(0x8a6b4a), D = WX.map((w, i) => {
      const x0 = i ? 2.35 : -2.35, g = new THREE.Group(); g.position.x = x0; s.scene.add(g); const top = mat(0x8d9a6a, { roughness: 1, emissive: 0xff4a10, emissiveIntensity: 0 }), sd = mat(0x8a6b4a, { roughness: 1, emissive: 0xff4a10, emissiveIntensity: 0 }); add(s, new THREE.BoxGeometry(4.2, 0.55, 3), [sd, sd, top, sd, sd, sd], [0, -0.275, 0], g);
      // 百葉箱（前のとびらを開けたところ）
      const h = new THREE.Group(); h.position.set(1.38, 0, -0.55); h.scale.setScalar(0.88); g.add(h); for (const a of [-0.42, 0.42]) for (const b of [-0.3, 0.3]) add(s, new THREE.BoxGeometry(0.08, 0.95, 0.08), white, [a, 0.47, b], h); add(s, new THREE.BoxGeometry(1.06, 0.07, 0.8), white, [0, 0.96, 0], h); add(s, new THREE.BoxGeometry(1.0, 1.25, 0.05), white, [0, 1.6, -0.36], h); for (const a of [-0.5, 0.5]) for (let j = 0; j < 8; j++) { const m = add(s, new THREE.BoxGeometry(0.05, 0.11, 0.72), white, [a, 1.07 + j * 0.15, 0], h); m.rotation.z = a > 0 ? -0.5 : 0.5; } for (const e of [-1, 1]) { const r = add(s, new THREE.BoxGeometry(0.72, 0.06, 1.0), white, [e * 0.31, 2.4, 0], h); r.rotation.z = -e * 0.4; }
      const t0 = thermo({ h: 0.95 }); t0.position.set(0, 1.0, 0); t0.scale.setScalar(0.85); h.add(t0); const th = thermo({ h: 2.35 }); th.position.set(0.12, 0.02, 0.75); g.add(th); for (let j = 0; j <= 3; j++) { const m = add(s, new THREE.BoxGeometry(0.16, 0.022, 0.02), mat(0x37505c), [0.12, 0.27 + ((10 + j * 5 - 8) / 17) * 2, 0.92], g); m.castShadow = false; } const tr = tree({ h: 1.25 }); tr.position.set(-1.7, 0, -1.0); g.add(tr);
      const sun = sunBall({ r: i ? 0.3 : 0.36, color: i ? 0xf3dfa6 : 0xffc447 }); g.add(sun); if (i) sun.userData.glow.material.opacity = 0.4;
      // 日光（太陽から地面へ）
      const nr = 90, ray = new THREE.InstancedMesh(new THREE.CylinderGeometry(0.02, 0.02, 0.34, 6), new THREE.MeshBasicMaterial({ color: 0xffa51f, toneMapped: false }), nr), A = Array.from({ length: nr }, () => ({ x: -1.85 + R() * 2.5, z: -1.1 + R() * 2.3, u: R(), k: R() })); ray.frustumCulled = false; g.add(ray);
      // 地面からのぼる熱
      const nh = 80, heat = new THREE.InstancedMesh(new THREE.SphereGeometry(0.055, 10, 8), new THREE.MeshBasicMaterial({ color: 0xf0492a, toneMapped: false, transparent: true, opacity: 0.85 }), nh), B = Array.from({ length: nh }, () => ({ x: -1.95 + R() * 3.9, z: -1.3 + R() * 2.7, u: R(), k: R() * 6.28, h: 1.3 + R() * 1.2 })); heat.frustumCulled = false; g.add(heat);
      if (i) { const cm = mat(0xc2c8d0, { roughness: 1, emissive: 0x6d747f, emissiveIntensity: 0.25 }), im = new THREE.InstancedMesh(new THREE.SphereGeometry(1, 16, 12), cm, 34), M = new THREE.Matrix4(), q = new THREE.Quaternion(); for (let j = 0; j < 34; j++) { const u = (j / 33 - 0.5) * 3.9; M.compose(V(u, 3.45 + Math.sin(j * 2.4) * 0.12, Math.sin(j * 1.7) * 0.75), q, V(0.52 + (j % 4) * 0.06, 0.3 + (j % 3) * 0.06, 0.5)); im.setMatrixAt(j, M); } im.castShadow = false; im.frustumCulled = false; g.add(im); }
      const lt = s.label('', [x0 + 0.12, 2.42, 0.75], { acc: !i, pri: 3 }), ln = s.label(w.nm, [x0 - 1.5, -0.72, 1.5], { pri: 1 });
      return { ...w, i, g, top, sd, th, t0, sun, ray, A, heat, B, lt, x0 };
    });
    const lm = s.label('', [0, 4.75, 0], { dk: true, pri: 4 }), lg = s.label('①地面があたたまる', [-1.75, -1.05, 1.5], { acc: true }), la = s.label('②空気があたたまる', [-3.55, 1.35, 1.1], {}), lc = s.label('雲が日光をさえぎる', [2.35, 3.25, 0.9], { dk: true }), M = new THREE.Matrix4(), Q = new THREE.Quaternion(), up = V(0, 1, 0), a = V(0, 0), b = V(0, 0), d = V(0, 0), one = V(1, 1, 1), sc = V(1, 1, 1), dayC = new THREE.Color(0xcfe5f1), duskC = new THREE.Color(0xf0d9c2); let T = 12, G = [0.8, 0.2];
    return (t, dt) => {
      T += (s.v.t - T) * Math.min(1, dt * 4 + (dt ? 0 : 1)); const S = sunI(T), th = Math.PI * (T - 6) / 12, gr = Math.max(0, Math.sin(Math.PI * cl((T - 6.3) / 13.2))); s.scene.background.copy(duskC).lerp(dayC, cl(S * 1.8)); s.sun.intensity = 0.8 + 1.1 * S; s.hemi.intensity = 1.4 + 0.1 * S;
      D.forEach((o, i) => {
        const heatK = gr * o.k, air = o.lo + o.amp * fday(T); o.top.color.copy(cool).lerp(hot, heatK * 0.85); o.top.emissiveIntensity = heatK * 0.35; o.sd.color.copy(soil).lerp(hot, heatK * 0.35); o.sd.emissiveIntensity = heatK * 0.12; o.th.userData.set(cl((air - 8) / 17)); o.t0.userData.set(cl((air - 8) / 17)); o.lt.set('気温 ' + Math.round(air) + '℃');
        o.sun.position.set(-1.75 * Math.cos(th), 0.35 + 3.95 * Math.sin(th), -1.2);
        const stop = i ? 3.4 : 0; o.ray.count = Math.round(90 * S * (i ? 0.8 : 1)); d.copy(o.sun.position).sub(V(-0.5, 0, 0)).normalize(); if (d.y < 0.25) { d.y = 0.25; d.normalize(); } Q.setFromUnitVectors(up, d);
        for (let j = 0; j < o.ray.count; j++) { const r = o.A[j], u = (r.u + t * 0.3) % 1, pass = !i || r.k < 0.22, y0 = pass ? 0 : stop, y1 = 4.1, y = y1 - (y1 - y0) * u; a.set(r.x + d.x / d.y * y * 0.6, y, r.z + d.z / d.y * y * 0.25); const z = Math.min(1, u * 6, (1 - u) * 10) * (i && y < 3.1 ? 0.7 : 1); if (Math.abs(a.x) > 2.3) sc.setScalar(0.0001); else sc.setScalar(Math.max(0.0001, z)); M.compose(a, Q, sc); o.ray.setMatrixAt(j, M); } o.ray.instanceMatrix.needsUpdate = true;
        o.heat.count = Math.round(80 * heatK); for (let j = 0; j < o.heat.count; j++) { const r = o.B[j], u = (r.u + t * 0.17) % 1, z = Math.max(0.0001, Math.min(1, u * 8) * (1 - u) * 1.2); M.makeScale(z, z, z); M.setPosition(r.x + Math.sin(u * 7 + r.k) * 0.12, 0.05 + u * r.h, r.z); o.heat.setMatrixAt(j, M); } o.heat.instanceMatrix.needsUpdate = true;
      });
      const v = s.v.t; lm.set(v < 8 ? '朝：気温が低い' : v < 11 ? '地面があたたまっていく' : v < 13 ? '日光がいちばん強い' : v < 15.5 ? '気温がいちばん高い' : v < 17.5 ? '日光が弱くなる' : '夕方：気温が下がる'); lg.show = gr > 0.55; la.show = gr > 0.55; lc.show = S > 0.3;
    };
  },
});
