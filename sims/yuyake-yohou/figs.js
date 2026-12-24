// 夕焼け：解説の3D図解（①光が空気の中を通る道のり ②沈んだ太陽が雲を下から照らす）
import { THREE, figure, add, mat } from '../../assets/three/fig3d.js';
import { person, sunBall, tree, house } from '../../assets/three/kit3d.js';
const R = Math.random, cl = x => Math.max(0, Math.min(1, x)), V = (x, y, z = 0) => new THREE.Vector3(x, y, z);

// ① 太陽の高さをスライダーで変える。空気の層は地球のまわりのうすい皮（厚さは強調）
figure('fig3d-1', {
  bg: 0x0d1626, size: 9, fov: 30, hemi: 1.15, sunI: 1.5, swing: 0.07, phMin: 0, shadows: false, cam: { tgt: [-0.75, 1.7, 0], dist: 9.6, th: 0.12, ph: 0.16 },
  ctl: [{ id: 'h', label: '太陽の高さ', min: 0, max: 90, step: 1, val: 75, fmt: v => v >= 60 ? '高い（昼）' : v >= 20 ? 'ななめ' : v >= 5 ? '低い（夕方）' : '地平線（日の入り）' }],
  build(s) {
    const E = 5, A = 6.15, C = V(0, -4.4);                                      // 地球と空気の層の半径（層の厚さは強調）
    const cut = r => new THREE.SphereGeometry(r, 90, 60, 0, Math.PI * 2, 0, 1.25), g = add(s, cut(E), mat(0x6f9f5a, { roughness: 0.95 }), C.toArray()); g.castShadow = false;
    const air = new THREE.Mesh(cut(A), mat(0x6fb6ee, { transparent: true, opacity: 0.17, depthWrite: false, side: THREE.DoubleSide, roughness: 1 })); air.position.copy(C); s.scene.add(air);
    const half = new THREE.Shape(); half.absarc(0, 0, A, 0.35, Math.PI - 0.35); half.absarc(0, 0, E, Math.PI - 0.35, 0.35, true); const sec = new THREE.Mesh(new THREE.ShapeGeometry(half, 80), new THREE.MeshBasicMaterial({ color: 0x8cc8f5, transparent: true, opacity: 0.2, depthWrite: false, side: THREE.DoubleSide })); sec.position.copy(C); s.scene.add(sec);
    const eye = V(-0.1, E + C.y + 0.55), man = person({ h: 0.85, shirt: 0xf2c14e }); man.position.set(0.02, E + C.y, 0); man.rotation.y = -1.2; s.scene.add(man);
    for (const [x, z, k] of [[1.0, -0.7, 0.5], [-1.2, -0.9, 0.42], [1.5, -0.1, 0.36]]) { const t = k > 0.45 ? house({ s: 0.24 }) : tree({ h: k }); t.position.set(x, C.y + Math.sqrt(E * E - x * x - z * z) - 0.02, z); t.rotation.z = -x / E; s.scene.add(t); }
    const sun = sunBall({ r: 0.42 }); s.scene.add(sun);
    // 光の筋：空気に入る前（白っぽい黄）→ 空気の中で青がぬけて赤くなる
    const seg = 60, beam = new THREE.InstancedMesh(new THREE.SphereGeometry(0.095, 10, 8), new THREE.MeshBasicMaterial({ toneMapped: false }), seg * 2), M = new THREE.Matrix4(), c = new THREE.Color(), W = new THREE.Color(0xfff3c4), O = new THREE.Color(0xff9a3c), Rd = new THREE.Color(0xff4a26); beam.frustumCulled = false; s.scene.add(beam); for (let i = 0; i < seg * 2; i++) beam.setColorAt(i, W);
    const nb = 230, blue = new THREE.InstancedMesh(new THREE.SphereGeometry(0.052, 8, 6), new THREE.MeshBasicMaterial({ color: 0x5aa8ff, toneMapped: false }), nb), B = Array.from({ length: nb }, () => ({ u: R(), a: V(R() - 0.5, R() - 0.5, R() - 0.5).normalize(), k: R() })); blue.frustumCulled = false; s.scene.add(blue);
    const lab = s.label('空気の中の道のり', [0, 0, 0], { acc: true }), lb = s.label('青い光が散らばる', [0, 0, 0], { dk: true }), le = s.label('見る人', [0.35, 0.35, 0.6], { dk: true }), la = s.label('空気の層', [2.1, 0.7, 0.6], { dk: true }), lg = s.label('', [1.1, 1.15, 0.6]);
    let h = 75; const p = V(0, 0), q = V(0, 0), d = V(0, 0);
    return (t, dt) => {
      h += (s.v.h - h) * Math.min(1, dt * 5 + (dt ? 0 : 1)); const a = h * Math.PI / 180; d.set(-Math.cos(a), Math.sin(a), 0);                 // 人から太陽への向き（左）
      const e = V(eye.x - C.x, eye.y - C.y), b = e.dot(d), L = -b + Math.sqrt(b * b - e.lengthSq() + A * A), far = Math.min(L + 2.2, Math.max(L + 0.7, 3.9)); sun.position.copy(eye).addScaledVector(d, far + 0.35);
      const red = cl((L - (A - E)) / 1.7);                                     // 道のりが長いほど赤い光が残る（色はイメージ）
      for (let i = 0; i < seg * 2; i++) { const u = ((i / (seg * 2)) - t * 0.06 % 1 + 1) % 1, r = u * far; p.copy(eye).addScaledVector(d, r); const k = cl(1 - r / L) * red; c.copy(W); if (r < L) c.lerp(O, cl(k * 2)).lerp(Rd, cl(k * 2 - 1)); const z = r < 0.1 ? 0.5 : 1; M.makeScale(z, z, z); M.setPosition(p); beam.setMatrixAt(i, M); beam.setColorAt(i, c); } beam.instanceMatrix.needsUpdate = beam.instanceColor.needsUpdate = true;
      const n = Math.round(nb * cl(0.22 + L / 3.4)); blue.count = n; for (let i = 0; i < n; i++) { const o = B[i], w = (o.k + t * 0.28) % 1, z = Math.sin(w * 3.14); q.copy(eye).addScaledVector(d, L * (0.06 + 0.94 * o.u)).addScaledVector(o.a, 0.12 + w * 0.85); M.makeScale(z, z, z); M.setPosition(q); blue.setMatrixAt(i, M); } blue.instanceMatrix.needsUpdate = true;
      p.copy(eye).addScaledVector(d, L * 0.55); lab.at(p.x - (h > 45 ? 1.15 : 0.35), p.y + (h > 45 ? 0 : -0.72), 0.3); lab.set(h < 20 ? '空気の中を長く通る' : h < 60 ? '空気の中の道のり' : '空気の中は短い'); q.copy(eye).addScaledVector(d, L * 0.5); lb.at(q.x + (h > 45 ? 1.25 : 0.1), q.y + (h > 45 ? -0.1 : 0.72), 0.4);
      lg.set(h < 5 ? '赤い光が届く' : h < 20 ? 'オレンジの光が届く' : '白っぽい光が届く'); lg.at(1.35, 1.75, 0.6); le.at(0.15, -0.1, 0.9);
    };
  },
});

// ② 日没のあと：太陽は地平線の下。雲の量で、光を受けるスクリーンが変わる
figure('fig3d-2', {
  bg: 0x46466e, fog: [26, 62], size: 12, fov: 34, hemi: 0.7, sunI: 0, swing: 0.05, phMin: -0.24, shadows: false, cam: { tgt: [0, 4.7, -3], dist: 13.5, th: 0, ph: -0.15 }, auto: 7,
  steps: [
    { b: '雲がない', note: '光を受け止める雲がないと、地平線の近くの色の変わり目だけで終わります。' },
    { b: 'ほどよい雲', note: '沈んだ太陽の光が、地平線の下から雲の底に当たります。雲がスクリーンになって、空が赤く焼けます。' },
    { b: '厚い雲', note: '雲が厚く広がると、太陽の光が届きません。空はそのまま暗くなります。' },
  ],
  build(s) {
    // 空の色（手前にも奥にも回りこむ大きな板）
    const cv = document.createElement('canvas'); cv.width = 4; cv.height = 256; const x2 = cv.getContext('2d'), tex = new THREE.CanvasTexture(cv); tex.colorSpace = THREE.SRGBColorSpace; const sky = new THREE.Mesh(new THREE.PlaneGeometry(120, 44), new THREE.MeshBasicMaterial({ map: tex, fog: false, toneMapped: false })); sky.position.set(0, 14, -34); s.scene.add(sky);
    const SK = [[[36, 44, 92], [120, 96, 140], [255, 158, 84]], [[58, 46, 98], [196, 92, 104], [255, 132, 58]], [[52, 56, 70], [70, 74, 88], [104, 98, 104]]]; let cur = SK[0].map(a => a.slice());
    const cv2 = document.createElement('canvas'); cv2.width = 4; cv2.height = 256; const y2 = cv2.getContext('2d'), tex2 = new THREE.CanvasTexture(cv2); tex2.colorSpace = THREE.SRGBColorSpace;   // 海にうつる空の色
    const paint = () => { const g = x2.createLinearGradient(0, 0, 0, 256), f = a => 'rgb(' + a.map(Math.round).join(',') + ')'; g.addColorStop(0.2, f(cur[0])); g.addColorStop(0.62, f(cur[1])); g.addColorStop(0.82, f(cur[2])); x2.fillStyle = g; x2.fillRect(0, 0, 4, 256); tex.needsUpdate = true;
      const q = y2.createLinearGradient(0, 0, 0, 256), d = (a, m) => f(a.map(v => v * m)); q.addColorStop(0, d(cur[2], 0.8)); q.addColorStop(0.1, d(cur[2], 0.62)); q.addColorStop(0.45, d(cur[1], 0.5)); q.addColorStop(1, d(cur[0], 0.45)); y2.fillStyle = q; y2.fillRect(0, 0, 4, 256); tex2.needsUpdate = true; };
    const sea = add(s, new THREE.PlaneGeometry(120, 60), new THREE.MeshBasicMaterial({ map: tex2, fog: false, toneMapped: false }), [0, 0, -14]); sea.rotation.x = -Math.PI / 2; const hill = add(s, new THREE.SphereGeometry(9, 50, 24), mat(0x2c3a34, { roughness: 1 }), [0, -8.35, -0.6]); hill.scale.set(1.25, 1, 0.55);
    const man = person({ h: 2.1, shirt: 0x24303c, pants: 0x1b222b }); man.position.set(0.1, 0.62, 0); man.rotation.y = Math.PI; s.scene.add(man); const kid = person({ h: 1.4, shirt: 0x4a2f38, pants: 0x1b222b, child: true }); kid.position.set(1.15, 0.58, 0); kid.rotation.y = Math.PI; s.scene.add(kid);
    const sun = sunBall({ r: 1.3, color: 0xffb347 }); sun.position.set(0, -2.4, -17); s.scene.add(sun);
    // 雲：小さな玉を集めて平たくする。頂点の向きで「下の面」だけを赤く光らせる
    const pt = new THREE.Vector3(), cg = new THREE.SphereGeometry(1, 11, 8), up = new THREE.MeshStandardMaterial({ color: 0x8d86a0, roughness: 1 }); const uni = { k: { value: 0 } };
    up.onBeforeCompile = sh => { sh.uniforms.uK = uni.k; sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nvarying float vDn;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvDn=clamp(-normal.y*0.9+0.42+normal.z*-0.15,0.0,1.0);'); sh.fragmentShader = sh.fragmentShader.replace('#include <common>', '#include <common>\nvarying float vDn;uniform float uK;').replace('#include <emissivemap_fragment>', '#include <emissivemap_fragment>\ntotalEmissiveRadiance+=mix(vec3(0.0),mix(vec3(0.55,0.16,0.2),vec3(1.25,0.34,0.08),vDn),vDn*uK);'); };
    const gray = mat(0x9a9caa, { roughness: 1, emissive: 0x3a3c48 }); const mk = (n, w, d, y, z0, k) => { const im = new THREE.InstancedMesh(cg, k > 1 ? gray : up, n * 16), M = new THREE.Matrix4(), q = new THREE.Quaternion(); let j = 0; const g = []; for (let i = 0; i < n; i++) { const cx = ((i * 0.618) % 1 - 0.5) * w, cz = z0 - ((i * 0.367) % 1) * d, cy = y + Math.sin(i * 2.1) * 0.5; for (let u = 0; u < 16; u++) { const a = R() * 6.28, l = Math.sqrt(R()) * 2 * k; pt.set(cx + Math.cos(a) * l * 1.7, cy + R() * 0.42 * (1 - l / (2.4 * k)), cz + Math.sin(a) * l * 0.6); const r = (0.42 + R() * 0.42) * k; M.compose(pt, q, new THREE.Vector3(r * 1.6, r * 0.5, r)); im.setMatrixAt(j++, M); } g.push(cx); } im.frustumCulled = false; s.scene.add(im); return im; };
    const some = mk(15, 24, 15, 7, -1, 1), thick = mk(34, 36, 20, 6.7, 1, 1.9);
    // 太陽から雲の底へのびる光
    const cr = document.createElement('canvas'); cr.width = 4; cr.height = 128; const y3 = cr.getContext('2d'), gr = y3.createLinearGradient(0, 0, 0, 128); gr.addColorStop(0, 'rgba(255,190,110,0)'); gr.addColorStop(0.45, 'rgba(255,190,110,.75)'); gr.addColorStop(1, 'rgba(255,200,120,1)'); y3.fillStyle = gr; y3.fillRect(0, 0, 4, 128); const rt = new THREE.CanvasTexture(cr); rt.colorSpace = THREE.SRGBColorSpace;
    const rays = new THREE.Group(); s.scene.add(rays); for (let i = 0; i < 7; i++) { const a = V((i - 3) * 0.25, -1.6, -17), b = V((i - 3) * 2.3, 6.6, -7 + Math.abs(i - 3) * 0.6), m = new THREE.Mesh(new THREE.CylinderGeometry(0.3, 0.05, 1, 12, 1, true), new THREE.MeshBasicMaterial({ map: rt, transparent: true, opacity: 0.4, depthWrite: false, toneMapped: false, fog: false })); m.position.copy(a).lerp(b, 0.5); m.scale.y = a.distanceTo(b); m.quaternion.setFromUnitVectors(V(0, 1, 0), b.clone().sub(a).normalize()); rays.add(m); }
    s.label('太陽は地平線の下', [-4.6, 1.0, -12], { dk: true }); const l1 = s.label('雲の底が照らされる', [2.4, 8.6, -7], { acc: true }), l2 = s.label('厚い雲で光が届かない', [0, 8.6, -7], { dk: true }), l0 = s.label('色の変わり目だけ', [0, 5.4, -12], { dk: true });
    let a1 = 0, a2 = 0, r = 0; paint();
    return (t, dt) => {
      const i = s.step, k = Math.min(1, dt * 1.6 + (dt ? 0 : 1)); let ch = 0; cur.forEach((c, u) => c.forEach((v, w) => { const n = v + (SK[i][u][w] - v) * k; if (Math.abs(n - v) > 0.05) ch = 1; c[w] = n; })); if (ch) paint();
      a1 += ((i === 1 ? 1 : 0) - a1) * k; a2 += ((i === 2 ? 1 : 0) - a2) * k; some.visible = a1 > 0.03; thick.visible = a2 > 0.03; some.position.set(Math.sin(t * 0.08) * 0.6, (1 - a1) * 4, (1 - a1) * -6); thick.position.set(t * 0.05 % 1, (1 - a2) * 7, 0); r += (a1 - r) * Math.min(1, dt * 1.8 + (dt ? 0 : 1)); uni.k.value = r * (0.92 + 0.08 * Math.sin(t * 0.8));
      rays.children.forEach((m, j) => { m.material.opacity = r * (0.24 + 0.12 * Math.sin(t * 1.4 + j)); }); rays.visible = r > 0.03; sun.visible = true; l0.show = i === 0; l1.show = i === 1; l2.show = i === 2;
    };
  },
});
