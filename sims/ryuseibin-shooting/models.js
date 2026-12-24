// 流星便：機体・機械・岩の模型（すべてこのゲームのために設計した形。面は計算で作る）
import { THREE } from './core.js';
const V = (x, y, z) => new THREE.Vector3(x, y, z);
const TAU = Math.PI * 2;

// ---- 装甲の表面（パネルの継ぎ目・ボルト・よごれ）を1枚の絵に描く ----------
export function hullTextures(size = 1024, seed = 7) {
  let s = seed; const R = () => (s = (s * 16807) % 2147483647) / 2147483647;
  const mk = () => { const c = document.createElement('canvas'); c.width = c.height = size; return c; };
  const H = mk(), g = H.getContext('2d'), C = mk(), c = C.getContext('2d'); const k = size / 1024;
  g.fillStyle = '#808080'; g.fillRect(0, 0, size, size); c.fillStyle = '#e4e4e4'; c.fillRect(0, 0, size, size);
  const rects = [];
  (function split(x, y, w, h, d) {
    if (d > 0 && (w > 90 * k || h > 90 * k) && (d > 3 || R() < 0.86)) {
      if (w * (0.7 + R() * 0.6) > h) { const m = w * (0.3 + R() * 0.4); split(x, y, m, h, d - 1); split(x + m, y, w - m, h, d - 1); }
      else { const m = h * (0.3 + R() * 0.4); split(x, y, w, m, d - 1); split(x, y + m, w, h - m, d - 1); }
    } else rects.push([x, y, w, h]);
  })(0, 0, size, size, 6);
  for (const [x, y, w, h] of rects) {
    const v = 118 + R() * 30 | 0; g.fillStyle = `rgb(${v},${v},${v})`; g.fillRect(x + 2 * k, y + 2 * k, w - 4 * k, h - 4 * k);
    const a = 200 + R() * 52 | 0; c.fillStyle = `rgb(${a},${a},${a})`; c.fillRect(x, y, w, h);
    g.strokeStyle = '#2a2a2a'; g.lineWidth = 3 * k; g.strokeRect(x, y, w, h); c.strokeStyle = 'rgba(40,40,40,.55)'; c.lineWidth = 2.5 * k; c.strokeRect(x, y, w, h);
    const t = R();
    if (t < 0.3) { g.fillStyle = '#d8d8d8'; const p = 9 * k; for (let i = p; i < w; i += 26 * k) for (const yy of [y + p, y + h - p]) { g.beginPath(); g.arc(x + i, yy, 2.6 * k, 0, TAU); g.fill(); } }
    else if (t < 0.45 && w > 50 * k && h > 40 * k) { g.fillStyle = '#303030'; for (let j = y + 12 * k; j < y + h - 12 * k; j += 9 * k) g.fillRect(x + w * 0.2, j, w * 0.6, 4 * k); c.fillStyle = 'rgba(30,30,30,.4)'; c.fillRect(x + w * 0.2, y + 10 * k, w * 0.6, h - 20 * k); }
    else if (t < 0.6) { g.fillStyle = '#b4b4b4'; g.fillRect(x + w * 0.25, y + h * 0.25, w * 0.5, h * 0.5); g.strokeStyle = '#555'; g.lineWidth = 2 * k; g.strokeRect(x + w * 0.25, y + h * 0.25, w * 0.5, h * 0.5); }
  }
  for (let i = 0; i < 260; i++) { const x = R() * size, y = R() * size, L = (10 + R() * 60) * k; c.strokeStyle = `rgba(${R() < 0.5 ? '20,18,16' : '255,255,255'},${0.05 + R() * 0.16})`; c.lineWidth = (0.6 + R() * 1.6) * k; c.beginPath(); c.moveTo(x, y); c.lineTo(x + L, y + (R() - 0.5) * 12 * k); c.stroke(); }
  for (let i = 0; i < 70; i++) { const x = R() * size, y = R() * size, r = (20 + R() * 90) * k; const q = c.createRadialGradient(x, y, 0, x, y, r); q.addColorStop(0, `rgba(34,28,22,${0.10 + R() * 0.16})`); q.addColorStop(1, 'rgba(34,28,22,0)'); c.fillStyle = q; c.fillRect(x - r, y - r, r * 2, r * 2); }
  // 高さの絵から、面の傾きの絵を作る
  const src = g.getImageData(0, 0, size, size).data, N = mk(), n = N.getContext('2d'), im = n.createImageData(size, size), d = im.data, m = size - 1;
  const hh = (x, y) => src[(((y & m) * size) + (x & m)) * 4];
  for (let y = 0; y < size; y++) for (let x = 0; x < size; x++) {
    const dx = (hh(x + 1, y) - hh(x - 1, y)) / 255 * 1.6, dy = (hh(x, y + 1) - hh(x, y - 1)) / 255 * 1.6, l = 1 / Math.hypot(dx, dy, 1), i = (y * size + x) * 4;
    d[i] = (-dx * l * 0.5 + 0.5) * 255; d[i + 1] = (dy * l * 0.5 + 0.5) * 255; d[i + 2] = (l * 0.5 + 0.5) * 255; d[i + 3] = 255;
  }
  n.putImageData(im, 0, 0);
  const T = (cv, srgb) => { const t = new THREE.CanvasTexture(cv); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = 4; if (srgb) t.colorSpace = THREE.SRGBColorSpace; return t; };
  return { map: T(C, true), normalMap: T(N) };
}

// 1つの材質で「金属の度合い・ざらつき・自分で光る強さ」を頂点ごとに変えられるようにする（描く回数を減らすため）
export function hullMaterial(tex, o = {}) {
  const m = new THREE.MeshStandardMaterial({ vertexColors: true, map: tex.map, normalMap: tex.normalMap, normalScale: new THREE.Vector2(0.55, 0.55), envMapIntensity: 1.25, side: THREE.DoubleSide, ...o });
  m.onBeforeCompile = sh => {
    sh.uniforms.uGlow = m.userData.glow = m.userData.glow || { value: 1 };
    sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nattribute vec3 mre;varying vec3 vMre;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvMre=mre;');
    sh.fragmentShader = sh.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 vMre;uniform float uGlow;')
      .replace('#include <roughnessmap_fragment>', 'float roughnessFactor=clamp(vMre.y*(1.35-.45*sampledDiffuseColor.r),.05,1.);')
      .replace('#include <metalnessmap_fragment>', 'float metalnessFactor=vMre.x;')
      .replace('#include <emissivemap_fragment>', 'totalEmissiveRadiance+=vColor.rgb*vMre.z*uGlow;diffuseColor.rgb*=1.-min(vMre.z,1.);');
  };
  return m;
}

// ---- 部品を集めて1つの形にまとめる --------------------------------------
export const MAT = { white: [0.05, 0.34, 0], paint: [0.12, 0.4, 0], tile: [0.1, 0.72, 0], steel: [0.95, 0.3, 0], dark: [0.8, 0.46, 0], gold: [1, 0.2, 0], glass: [0.7, 0.07, 0], glow: [0, 1, 6], glow2: [0, 1, 2.2] };
export class Kit {
  constructor(uv = 0.32) { this.g = []; this.uv = uv; }
  add(geo, color, mat = 'paint', { p = [0, 0, 0], r = [0, 0, 0], s = [1, 1, 1], uv } = {}) {
    const g = geo.index ? geo.toNonIndexed() : geo.clone(); if (!g.attributes.normal) g.computeVertexNormals();
    const ss = typeof s === 'number' ? [s, s, s] : s;
    g.applyMatrix4(new THREE.Matrix4().compose(V(...p), new THREE.Quaternion().setFromEuler(new THREE.Euler(...r)), V(...ss)));
    const n = g.attributes.position.count, P = g.attributes.position, N = g.attributes.normal, U = new Float32Array(n * 2), C = new Float32Array(n * 3), M = new Float32Array(n * 3), k = uv || this.uv, m = MAT[mat] || mat, c = new THREE.Color(color);
    for (let i = 0; i < n; i += 3) { // 面の向きに合わせて模様を貼る
      const ax = Math.abs(N.getX(i) + N.getX(i + 1) + N.getX(i + 2)), ay = Math.abs(N.getY(i) + N.getY(i + 1) + N.getY(i + 2)), az = Math.abs(N.getZ(i) + N.getZ(i + 1) + N.getZ(i + 2));
      for (let j = i; j < i + 3; j++) { const x = P.getX(j), y = P.getY(j), z = P.getZ(j); const [a, b] = ax > ay && ax > az ? [z, y] : ay > az ? [x, z] : [x, y]; U[j * 2] = a * k; U[j * 2 + 1] = b * k; }
    }
    for (let i = 0; i < n; i++) { C.set([c.r, c.g, c.b], i * 3); M.set(m, i * 3); }
    g.setAttribute('uv', new THREE.BufferAttribute(U, 2)); this.g.push([g, C, M]); return this;
  }
  // 同じ部品を x 軸のまわりに n 個ならべる
  ring(n, f) { for (let i = 0; i < n; i++) f(i / n * TAU, i); return this; }
  build() {
    let n = 0; for (const [g] of this.g) n += g.attributes.position.count;
    const out = new THREE.BufferGeometry(), A = { position: 3, normal: 3, uv: 2, color: 3, mre: 3 }, B = {}; for (const k in A) B[k] = new Float32Array(n * A[k]);
    let o = 0; for (const [g, C, M] of this.g) { const c = g.attributes.position.count; for (const k of ['position', 'normal', 'uv']) B[k].set(g.attributes[k].array, o * A[k]); B.color.set(C, o * 3); B.mre.set(M, o * 3); o += c; g.dispose(); }
    for (const k in A) out.setAttribute(k, new THREE.BufferAttribute(B[k], A[k])); out.computeBoundingSphere(); this.g = []; return out;
  }
}
const box = (x, y, z) => new THREE.BoxGeometry(x, y, z), cyl = (a, b, h, n = 24, open = false) => new THREE.CylinderGeometry(a, b, h, n, 1, open), sph = (r, a = 24, b = 16) => new THREE.SphereGeometry(r, a, b), tor = (R, r, a = 12, b = 48, arc = TAU) => new THREE.TorusGeometry(R, r, a, b, arc);
const X = [0, 0, -Math.PI / 2]; // 円柱を x 向きにする

// 断面をつないで、なめらかな胴体を作る。sec = [x, 中心y, 上の高さ, 下の深さ, 半分の幅, 角ばり]
export function loft(sec, seg = 28, cap = true) {
  const pos = [], idx = [], rows = [], sub = 5;
  const cr = (a, b, c, d, t) => 0.5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t * t * t);
  for (let i = 0; i < sec.length - 1; i++) for (let k = 0; k < sub; k++) { const t = k / sub, a = sec[Math.max(0, i - 1)], b = sec[i], c = sec[i + 1], d = sec[Math.min(sec.length - 1, i + 2)]; rows.push(b.map((_, j) => j === 0 ? b[0] + (c[0] - b[0]) * t : j < 5 && j > 1 ? Math.max(0.004, cr(a[j], b[j], c[j], d[j], t)) : cr(a[j], b[j], c[j], d[j], t))); }
  rows.push(sec[sec.length - 1]);
  for (const [x, y, u, dn, w, n] of rows) for (let j = 0; j < seg; j++) { const a = j / seg * TAU, c = Math.cos(a), s = Math.sin(a), e = 2 / n; pos.push(x, y + (s > 0 ? u : dn) * Math.sign(s) * Math.abs(s) ** e, w * Math.sign(c) * Math.abs(c) ** e); }
  for (let i = 0; i < rows.length - 1; i++) for (let j = 0; j < seg; j++) { const a = i * seg + j, b = i * seg + (j + 1) % seg; idx.push(a, a + seg, b, b, a + seg, b + seg); }
  if (cap) for (const [r, f] of [[0, 1], [rows.length - 1, 0]]) { const c = pos.length / 3; pos.push(rows[r][0], rows[r][1], 0); for (let j = 0; j < seg; j++) { const a = r * seg + j, b = r * seg + (j + 1) % seg; f ? idx.push(c, a, b) : idx.push(c, b, a); } }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setIndex(idx); g.computeVertexNormals(); return g;
}
// 翼：付け根から先へ。pts = [x前, x後, y, z, 厚み]
export function wing(pts, seg = 14) {
  const pos = [], idx = [], n = seg * 2;
  for (const [xf, xb, y, z, th] of pts) for (let j = 0; j < n; j++) { const up = j < seg, t = up ? j / (seg - 1) : 1 - (j - seg) / (seg - 1), h = th * 2.6 * Math.sqrt(t) * (1 - t) + 0.004; pos.push(xf + (xb - xf) * t, y + (up ? h : -h * 0.55), z); }
  for (let i = 0; i < pts.length - 1; i++) for (let j = 0; j < n; j++) { const a = i * n + j, b = i * n + (j + 1) % n; idx.push(a, b, a + n, b, b + n, a + n); }
  const e = (pts.length - 1) * n; for (let j = 1; j < n - 1; j++) idx.push(e, e + j, e + j + 1);
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setIndex(idx); g.computeVertexNormals(); return g;
}
const crystal = (r, h) => { const g = cyl(r * 0.55, r, h, 6); g.translate(0, h / 2, 0); const t = new THREE.ConeGeometry(r * 0.55, h * 0.45, 6); t.translate(0, h * 1.225, 0); return [g, t]; };

const W = 0xc3c9d0, OR = 0xff6418, BK = 0x14171b, ST = 0x8b939c, GM = 0x3a4149, HZ = 0xd99a12, RD = 0xff2a14, CY = 0x35d6ff;

// ---- 自機「ツバメ号」：前進翼・細い機首・尾の重力リング ---------------------
export function shipGeo() {
  const k = new Kit(0.55);
  k.add(loft([[1.95, -0.06, 0.012, 0.012, 0.012, 2], [1.72, -0.05, 0.05, 0.05, 0.06, 2.1], [1.2, -0.02, 0.13, 0.12, 0.17, 2.3], [0.6, 0.02, 0.22, 0.18, 0.27, 2.6], [0, 0.03, 0.27, 0.22, 0.33, 2.9], [-0.6, 0.03, 0.25, 0.22, 0.34, 3], [-1.05, 0.03, 0.2, 0.19, 0.28, 2.6], [-1.35, 0.03, 0.15, 0.15, 0.2, 2.2]]), W, 'white');
  k.add(loft([[1.62, -0.09, 0.02, 0.05, 0.05, 2.2], [1.1, -0.08, 0.05, 0.11, 0.17, 2.6], [0.3, -0.06, 0.08, 0.17, 0.3, 3.2], [-0.6, -0.06, 0.08, 0.18, 0.33, 3.2], [-1.0, -0.05, 0.05, 0.14, 0.24, 2.6]]), BK, 'tile');
  k.add(loft([[1.02, 0.1, 0.02, 0.02, 0.03, 2], [0.86, 0.13, 0.09, 0.04, 0.1, 2.1], [0.55, 0.2, 0.15, 0.05, 0.15, 2.2], [0.2, 0.25, 0.12, 0.05, 0.14, 2.2], [-0.08, 0.27, 0.03, 0.02, 0.05, 2]]), 0x2b1606, 'glass');
  k.add(loft([[0.05, 0.27, 0.03, 0.02, 0.05, 2.4], [-0.4, 0.29, 0.08, 0.06, 0.1, 2.8], [-0.95, 0.24, 0.05, 0.05, 0.07, 2.4]]), OR, 'paint');
  for (const s of [1, -1]) {
    // 前に向かってのびる翼（先のほうが前にある）
    k.add(wing([[0.1, -1.0, 0.0, 0.24 * s, 0.11], [0.12, -0.78, 0.0, 0.7 * s, 0.075], [0.36, -0.36, 0.02, 1.35 * s, 0.045], [0.52, -0.02, 0.04, 1.72 * s, 0.02]]), W, 'white');
    k.add(wing([[0.37, 0.12, 0.024, 1.33 * s, 0.05], [0.53, 0.29, 0.044, 1.725 * s, 0.026]]), OR, 'paint');
    k.add(wing([[-0.32, -0.74, 0.012, 0.74 * s, 0.05], [-0.13, -0.42, 0.024, 1.3 * s, 0.032]]), 0x50575f, 'dark');
    k.add(wing([[1.28, 0.98, 0.0, 0.13 * s, 0.04], [1.2, 1.02, 0.06, 0.46 * s, 0.015]]), OR, 'paint');
    k.add(cyl(0.035, 0.05, 0.85, 12), ST, 'steel', { p: [0.5, 0.03, 1.72 * s], r: X }); k.add(sph(0.05, 12, 8), s > 0 ? 0x2bff88 : RD, 'glow', { p: [0.95, 0.03, 1.72 * s] });
    k.add(loft([[0.15, -0.02, 0.1, 0.1, 0.08, 2.4], [-0.3, -0.02, 0.13, 0.13, 0.11, 2.6], [-1.05, -0.02, 0.1, 0.1, 0.09, 2.2]]), 0xc9ced3, 'steel', { p: [0, 0, 0.44 * s] });
    k.add(cyl(0.085, 0.06, 0.16, 18, true), BK, 'dark', { p: [-1.12, -0.02, 0.44 * s], r: X }); k.add(cyl(0.062, 0.062, 0.02, 18), CY, 'glow', { p: [-1.06, -0.02, 0.44 * s], r: X });
    k.add(wing([[-0.75, -1.2, 0.22, 0, 0.05], [-1.12, -1.42, 0.62, 0, 0.018]].map(p => [p[0], p[1], p[2], p[3] + 0, p[4]])), W, 'white', { r: [0.0, 0, 0], p: [0, 0, 0.001 * s] });
  }
  // 尾の重力リング（船の推進装置）
  k.add(tor(0.52, 0.065, 14, 64), 0xdfe4e8, 'steel', { p: [-1.18, 0.03, 0], r: [0, Math.PI / 2, 0] });
  k.add(tor(0.445, 0.022, 10, 64), CY, 'glow', { p: [-1.18, 0.03, 0], r: [0, Math.PI / 2, 0] });
  k.ring(12, a => k.add(box(0.17, 0.05, 0.07), BK, 'dark', { p: [-1.18, 0.03 + Math.cos(a) * 0.575, Math.sin(a) * 0.575], r: [a, 0, 0] }));
  k.ring(3, a => k.add(box(0.34, 0.36, 0.035), GM, 'steel', { p: [-1.12, 0.03 + Math.cos(a + 0.52) * 0.32, Math.sin(a + 0.52) * 0.32], r: [a + 0.52, 0, 0] }));
  k.add(cyl(0.19, 0.12, 0.3, 24, true), 0x3b3026, 'steel', { p: [-1.45, 0.03, 0], r: X }); k.add(cyl(0.13, 0.13, 0.02, 20), CY, 'glow', { p: [-1.36, 0.03, 0], r: X });
  // 腹にかかえた荷物（星の種のカプセル）
  k.add(new THREE.CapsuleGeometry(0.12, 0.42, 8, 18), 0xf2b233, 'gold', { p: [0.05, -0.33, 0], r: X }); k.add(tor(0.125, 0.018, 8, 28), BK, 'dark', { p: [0.2, -0.33, 0], r: [0, Math.PI / 2, 0] }); k.add(tor(0.125, 0.018, 8, 28), BK, 'dark', { p: [-0.1, -0.33, 0], r: [0, Math.PI / 2, 0] });
  return k.build();
}

// ---- 暴走した採掘機械たち（左を向く） -------------------------------------
export function enemyGeos() {
  const G = {};
  { // 偵察機：1つ目の玉と3枚のひれ
    const k = new Kit(0.7); k.add(sph(0.36, 28, 20), GM, 'dark'); k.add(tor(0.37, 0.05, 10, 40), HZ, 'paint', { r: [0, Math.PI / 2, 0], p: [0.05, 0, 0] });
    k.add(cyl(0.2, 0.25, 0.16, 24), BK, 'steel', { p: [-0.32, 0, 0], r: X }); k.add(sph(0.15, 20, 14), RD, 'glow', { p: [-0.36, 0, 0] });
    k.ring(3, a => { const c = Math.cos(a), s = Math.sin(a); k.add(box(0.5, 0.42, 0.045), 0x5a626b, 'dark', { p: [0.3, c * 0.45, s * 0.45], r: [a, 0, -0.0] }); k.add(box(0.7, 0.06, 0.07), HZ, 'paint', { p: [0.36, c * 0.67, s * 0.67], r: [a, 0, 0] }); });
    k.add(cyl(0.15, 0.1, 0.25, 18, true), ST, 'steel', { p: [0.45, 0, 0], r: X }); k.add(cyl(0.1, 0.1, 0.02, 16), 0xff8a2a, 'glow', { p: [0.42, 0, 0], r: X }); G.scout = k.build();
  }
  { // 突撃機：とがったくさび
    const k = new Kit(0.6); k.add(loft([[-1.05, 0, 0.01, 0.01, 0.01, 2], [-0.6, 0, 0.09, 0.09, 0.16, 2.4], [0, 0, 0.17, 0.15, 0.27, 3.2], [0.55, 0, 0.16, 0.14, 0.24, 3.2], [0.72, 0, 0.1, 0.1, 0.16, 2.4]]), 0x4b2320, 'dark');
    for (const s of [1, -1]) { k.add(wing([[-0.35, 0.6, 0, 0.2 * s, 0.07], [0.3, 0.85, -0.03, 0.85 * s, 0.02]].map(p => p)), 0x23272c, 'dark'); k.add(box(0.9, 0.05, 0.05), HZ, 'paint', { p: [0.36, -0.03, 0.86 * s] }); k.add(cyl(0.08, 0.06, 0.3, 14, true), ST, 'steel', { p: [0.8, 0, 0.12 * s], r: X }); k.add(cyl(0.06, 0.06, 0.02, 12), 0xff7a22, 'glow', { p: [0.74, 0, 0.12 * s], r: X }); }
    k.add(box(0.36, 0.035, 0.2), RD, 'glow', { p: [-0.38, 0.13, 0], r: [0, 0, 0.16] }); G.dart = k.build();
  }
  { // 採掘機：ドリルの腕を2本持つ重い機械
    const k = new Kit(0.45); k.add(loft([[-0.75, 0, 0.3, 0.3, 0.32, 4], [-0.4, 0, 0.5, 0.45, 0.5, 5], [0.4, 0.02, 0.55, 0.45, 0.52, 5], [0.8, 0.02, 0.34, 0.3, 0.36, 4]]), HZ, 'paint'); k.add(box(1.0, 0.24, 1.12), GM, 'dark', { p: [0.05, 0, 0] }); k.add(box(0.5, 0.2, 0.62), BK, 'dark', { p: [0.1, 0.56, 0] });
    k.add(cyl(0.17, 0.2, 0.14, 24), BK, 'steel', { p: [-0.78, 0.05, 0], r: X }); k.add(sph(0.14, 18, 12), RD, 'glow', { p: [-0.82, 0.05, 0] });
    for (const s of [1, -1]) { k.add(cyl(0.1, 0.1, 0.55, 14), ST, 'steel', { p: [-0.1, 0.62 * s, 0.18], r: [0.3 * s, 0, 0] }); k.add(cyl(0.2, 0.2, 0.6, 20), GM, 'dark', { p: [-0.3, 0.86 * s, 0.24], r: X }); for (let i = 0; i < 5; i++) k.add(new THREE.ConeGeometry(0.21 - i * 0.034, 0.2, 9), ST, 'steel', { p: [-0.68 - i * 0.13, 0.86 * s, 0.24], r: [i * 0.7, 0, Math.PI / 2] }); }
    k.ring(2, (a, i) => { k.add(cyl(0.16, 0.12, 0.3, 18, true), ST, 'steel', { p: [0.92, i ? 0.2 : -0.16, 0], r: X }); k.add(cyl(0.12, 0.12, 0.02, 16), 0xff8a2a, 'glow', { p: [0.86, i ? 0.2 : -0.16, 0], r: X }); }); G.miner = k.build();
  }
  { // 砲台：岩に取りつく
    const k = new Kit(0.6); k.add(cyl(0.62, 0.8, 0.28, 8), GM, 'dark', { p: [0, 0.05, 0] }); k.ring(8, a => k.add(box(0.14, 0.1, 0.14), ST, 'steel', { p: [Math.cos(a) * 0.62, 0.22, Math.sin(a) * 0.62], r: [0, -a, 0] })); k.add(sph(0.46, 24, 16), HZ, 'paint', { p: [0, 0.36, 0], s: [1, 0.85, 1] }); k.add(tor(0.46, 0.05, 8, 32), BK, 'dark', { p: [0, 0.36, 0], r: [Math.PI / 2, 0, 0] }); G.turretBase = k.build();
    const b = new Kit(0.6); for (const s of [1, -1]) { b.add(cyl(0.07, 0.09, 0.85, 14), ST, 'steel', { p: [0.5, 0, 0.15 * s], r: X }); b.add(cyl(0.11, 0.11, 0.14, 14), BK, 'dark', { p: [0.9, 0, 0.15 * s], r: X }); } b.add(box(0.34, 0.26, 0.5), GM, 'dark'); b.add(box(0.05, 0.08, 0.3), RD, 'glow', { p: [0.18, 0.12, 0] }); G.turretGun = b.build();
  }
  { // 機雷：重力に引かれて落ちてくる
    const k = new Kit(0.8); k.add(new THREE.IcosahedronGeometry(0.46, 2), 0x2a2e34, 'dark'); const ico = new THREE.IcosahedronGeometry(1, 0).attributes.position, seen = new Set();
    for (let i = 0; i < ico.count; i++) { const v = V(ico.getX(i), ico.getY(i), ico.getZ(i)), id = v.toArray().map(n => n.toFixed(2)).join(); if (seen.has(id)) continue; seen.add(id); const q = new THREE.Quaternion().setFromUnitVectors(V(0, 1, 0), v), e = new THREE.Euler().setFromQuaternion(q); k.add(cyl(0.045, 0.09, 0.3, 10), ST, 'steel', { p: v.clone().multiplyScalar(0.58).toArray(), r: [e.x, e.y, e.z] }); k.add(sph(0.07, 10, 8), 0xff3a1a, 'glow', { p: v.clone().multiplyScalar(0.75).toArray() }); }
    k.add(tor(0.47, 0.035, 8, 40), HZ, 'paint'); G.mine = k.build();
  }
  { // 回転機：輪の中に目がある
    const k = new Kit(0.45); k.add(tor(0.95, 0.17, 14, 56), GM, 'dark'); k.add(tor(0.95, 0.06, 8, 56), 0xff3a1a, 'glow2', { p: [0, 0, 0.15] }); k.ring(8, (a, i) => { const c = Math.cos(a), s = Math.sin(a); k.add(box(0.34, 0.42, 0.42), i % 2 ? HZ : 0x59616a, 'paint', { p: [c * 0.95, s * 0.95, 0], r: [0, 0, a] }); }); k.ring(4, a => k.add(box(0.7, 0.07, 0.07), ST, 'steel', { p: [Math.cos(a) * 0.5, Math.sin(a) * 0.5, 0], r: [0, 0, a] })); k.add(sph(0.36, 28, 20), BK, 'steel'); k.add(sph(0.2, 20, 14), RD, 'glow', { p: [0, 0, 0.24] }); G.ring = k.build();
  }
  { // 輸送機：荷物（強化カプセル）を落とす
    const k = new Kit(0.5); k.add(loft([[-0.8, 0, 0.12, 0.12, 0.16, 2.4], [-0.45, 0, 0.3, 0.26, 0.34, 3.4], [0.5, 0, 0.3, 0.26, 0.34, 3.6], [0.75, 0, 0.16, 0.16, 0.2, 2.6]]), 0x6d767f, 'dark'); for (const s of [1, -1]) { k.add(cyl(0.2, 0.2, 0.9, 22), 0x2f7f8c, 'paint', { p: [0.05, -0.05, 0.5 * s], r: X }); k.add(tor(0.2, 0.03, 8, 28), CY, 'glow2', { p: [-0.2, -0.05, 0.5 * s], r: [0, Math.PI / 2, 0] }); } k.add(box(0.1, 0.09, 0.3), CY, 'glow', { p: [-0.72, 0.09, 0] }); k.add(cyl(0.13, 0.09, 0.26, 16, true), ST, 'steel', { p: [0.86, 0, 0], r: X }); k.add(cyl(0.09, 0.09, 0.02, 14), 0xff8a2a, 'glow', { p: [0.8, 0, 0], r: X }); G.cargo = k.build();
  }
  return G;
}

// ---- 大型機（各ステージの最後）。parts は動かせる部品 -------------------------
export function bossParts(kind) {
  const K = () => new Kit(0.22), out = {};
  if (kind === 1) { // 軌道掃除機：太い胴と4本の腕、太陽電池の羽
    const k = K(); k.add(cyl(1.5, 1.5, 2.6, 40), 0x7c858e, 'dark', { r: X, p: [0.3, 0, 0] }); k.add(cyl(1.15, 1.5, 0.7, 40), HZ, 'paint', { r: [0, 0, Math.PI / 2], p: [-1.3, 0, 0] }); k.add(cyl(1.62, 1.62, 0.3, 40), BK, 'dark', { r: X, p: [0.9, 0, 0] }); k.add(cyl(1.62, 1.62, 0.12, 40), 0xff4a1a, 'glow2', { r: X, p: [0.55, 0, 0] }); k.ring(12, a => k.add(box(1.9, 0.18, 0.12), GM, 'steel', { p: [0.3, Math.cos(a) * 1.52, Math.sin(a) * 1.52], r: [a, 0, 0] })); k.ring(3, a => { k.add(cyl(0.42, 0.3, 0.7, 24, true), ST, 'steel', { r: X, p: [1.95, Math.cos(a) * 0.75, Math.sin(a) * 0.75] }); k.add(cyl(0.3, 0.3, 0.04, 20), 0xff8a2a, 'glow', { r: X, p: [1.75, Math.cos(a) * 0.75, Math.sin(a) * 0.75] }); }); out.body = k.build();
    const a = K(); a.add(box(0.34, 2.2, 0.42), GM, 'dark', { p: [-0.9, 1.9, 0], r: [0, 0, 0.35] }); a.add(cyl(0.34, 0.34, 0.6, 22), HZ, 'paint', { p: [-1.28, 2.95, 0], r: [Math.PI / 2, 0, 0] }); a.add(box(1.5, 0.3, 0.36), ST, 'steel', { p: [-2.0, 2.75, 0], r: [0, 0, 0.35] }); a.add(new THREE.ConeGeometry(0.22, 0.9, 4), 0xc9ced3, 'steel', { p: [-3.0, 2.3, 0], r: [0, 0, 2.0] }); a.add(box(0.12, 0.12, 0.44), RD, 'glow', { p: [-1.28, 2.95, 0] }); out.arm = a.build();
    const w = K(); w.add(box(1.5, 3.4, 0.07), 0x10265c, 'glass', { p: [0.6, 3.6, 0], uv: 0.6 }); for (let i = 0; i < 5; i++) w.add(box(1.56, 0.05, 0.1), ST, 'steel', { p: [0.6, 2.1 + i * 0.75, 0] }); w.add(box(0.12, 4, 0.12), ST, 'steel', { p: [0.6, 3, 0] }); out.wing = w.build();
  } else if (kind === 2) { // 掘削母艦：巨大なドリルと、背中の排熱口
    const k = K(); k.add(loft([[-1.4, 0, 1.5, 1.5, 1.4, 5], [0, 0.1, 1.9, 1.7, 1.7, 5], [2.4, 0.2, 1.8, 1.6, 1.6, 5], [3.6, 0.2, 1.1, 1.1, 1.1, 4]], 32), HZ, 'paint'); k.add(box(3.4, 0.7, 3.5), GM, 'dark', { p: [1, -0.1, 0] }); k.add(box(2.6, 0.5, 1.7), BK, 'dark', { p: [1.1, 2.05, 0] }); for (let i = 0; i < 5; i++) k.add(box(0.2, 0.4, 1.5), ST, 'steel', { p: [0.1 + i * 0.5, 2.3, 0] }); for (const s of [1, -1]) { k.add(cyl(0.45, 0.45, 3.2, 24), 0x59616a, 'dark', { r: X, p: [1.2, -1.5, 1.0 * s] }); k.add(cyl(0.5, 0.36, 0.7, 24, true), ST, 'steel', { r: X, p: [3.6, 0.2 + 0.6 * s, 0.4] }); k.add(cyl(0.36, 0.36, 0.05, 20), 0xff8a2a, 'glow', { r: X, p: [3.45, 0.2 + 0.6 * s, 0.4] }); } k.add(cyl(1.75, 1.75, 0.35, 44), ST, 'steel', { r: X, p: [-1.5, 0, 0] }); k.ring(14, a => k.add(sph(0.1, 10, 8), 0xffb020, 'glow', { p: [-1.5, Math.cos(a) * 1.75, Math.sin(a) * 1.75] })); out.body = k.build();
    const d = K(); for (let i = 0; i < 9; i++) { const r = 1.6 * (1 - i / 9.6); d.add(new THREE.ConeGeometry(r, 0.62, 14), i % 2 ? 0x9aa2aa : 0x5a626b, 'steel', { p: [-1.95 - i * 0.36, 0, 0], r: [i * 0.42, 0, Math.PI / 2] }); d.ring(5, a => d.add(box(0.26, 0.2, 0.2), 0xd6dade, 'steel', { p: [-1.75 - i * 0.36, Math.cos(a + i * 0.42) * r, Math.sin(a + i * 0.42) * r], r: [a + i * 0.42, 0, 0.5] })); } out.drill = d.build();
    const c = K(); c.add(cyl(0.75, 0.9, 0.35, 28), BK, 'dark'); c.add(cyl(0.6, 0.6, 0.4, 24), 0xff5a14, 'glow'); out.core = c.build();
  } else if (kind === 3) { // 嵐の発電機：たまった電気を落とす塔
    const k = K(); k.add(sph(1.15, 40, 28), BK, 'steel'); k.add(sph(0.7, 28, 20), 0x7fd8ff, 'glow', { p: [-0.62, 0, 0.3] }); for (const s of [1, -1]) { for (let i = 0; i < 6; i++) k.add(tor(1.1 - i * 0.14, 0.13, 12, 44), i % 2 ? 0xb36a2e : 0xd68a42, 'gold', { p: [0, (1.25 + i * 0.36) * s, 0], r: [Math.PI / 2, 0, 0] }); k.add(cyl(0.16, 0.34, 2.6, 20), GM, 'dark', { p: [0, 2.3 * s, 0] }); k.add(sph(0.34, 24, 16), 0xdfe4e8, 'steel', { p: [0, 3.7 * s, 0] }); } out.body = k.build();
    const r = K(); r.add(tor(2.3, 0.2, 14, 80), 0x59616a, 'dark'); r.add(tor(2.3, 0.07, 8, 80), 0x6ad0ff, 'glow2', { p: [0, 0, 0.18] }); r.ring(6, a => { r.add(box(0.7, 0.6, 0.7), HZ, 'paint', { p: [Math.cos(a) * 2.3, Math.sin(a) * 2.3, 0], r: [0, 0, a] }); r.add(new THREE.ConeGeometry(0.2, 0.8, 12), ST, 'steel', { p: [Math.cos(a) * 2.95, Math.sin(a) * 2.95, 0], r: [0, 0, a - Math.PI / 2] }); }); out.ring = r.build();
  } else if (kind === 4) { // 氷晶機：氷のかたまりに寄生した機械
    const k = K(); let s = 11; const R = () => (s = (s * 16807) % 2147483647) / 2147483647; k.add(new THREE.IcosahedronGeometry(1.25, 1), 0x9fd6ee, [0.1, 0.12, 0.12]); for (let i = 0; i < 26; i++) { const v = V(R() - 0.35, R() - 0.5, R() - 0.5).normalize(), e = new THREE.Euler().setFromQuaternion(new THREE.Quaternion().setFromUnitVectors(V(0, 1, 0), v)); for (const g of crystal(0.16 + R() * 0.3, 1 + R() * 1.7)) k.add(g, i % 3 ? 0xbfe9fa : 0x74bfe6, [0.15, 0.1, 0.1], { p: v.clone().multiplyScalar(0.7).toArray(), r: [e.x, e.y, e.z] }); } k.add(cyl(0.85, 1.05, 0.6, 32), GM, 'dark', { p: [-1.05, 0, 0], r: [0, 0, Math.PI / 2] }); k.add(sph(0.62, 28, 20), 0xff3b6a, 'glow', { p: [-1.2, 0, 0] }); k.add(tor(0.95, 0.12, 12, 44), HZ, 'paint', { p: [-1.3, 0, 0], r: [0, Math.PI / 2, 0] }); out.body = k.build();
    const c = K(); for (const g of crystal(0.42, 1.0)) { c.add(g, 0xbfe9fa, [0.15, 0.1, 0.16], { p: [0, -0.2, 0] }); } for (const g of crystal(0.42, 0.5)) c.add(g, 0x9fd6ee, [0.15, 0.1, 0.16], { p: [0, 0.2, 0], r: [0, 0, Math.PI] }); out.shard = c.build();
  } else { // 重力炉：3つの輪がまわる、重力をあやつる機械
    const k = K(); k.add(new THREE.IcosahedronGeometry(1.15, 4), 0x0b0c10, 'glass'); k.ring(6, a => { k.add(box(0.35, 1.0, 0.35), GM, 'dark', { p: [Math.cos(a) * 1.2, Math.sin(a) * 1.2, 0], r: [0, 0, a - Math.PI / 2] }); k.add(box(0.14, 0.5, 0.4), 0xb06bff, 'glow', { p: [Math.cos(a) * 1.35, Math.sin(a) * 1.35, 0], r: [0, 0, a - Math.PI / 2] }); }); out.body = k.build();
    [1.9, 2.5, 3.1].forEach((r, i) => { const q = K(); q.add(tor(r, 0.17 + i * 0.03, 14, 96), [0x7c858e, 0x4a525b, 0x2e343b][i], 'steel'); q.add(tor(r, 0.06, 8, 96), 0xb06bff, 'glow2', { p: [0, 0, 0.17] }); q.ring(4 + i * 2, a => q.add(box(0.5, 0.62, 0.62), i === 1 ? HZ : 0x59616a, 'paint', { p: [Math.cos(a) * r, Math.sin(a) * r, 0], r: [0, 0, a] })); out['ring' + i] = q.build(); });
  }
  return out;
}

// 強化カプセル
export function capsuleGeo() { const k = new Kit(0.8); k.add(tor(0.42, 0.06, 10, 40), 0xdfe4e8, 'steel'); k.ring(4, a => k.add(box(0.12, 0.2, 0.18), BK, 'dark', { p: [Math.cos(a) * 0.42, Math.sin(a) * 0.42, 0], r: [0, 0, a] })); k.add(new THREE.OctahedronGeometry(0.24, 0), 0xffffff, [0, 1, 0]); return k.build(); }

// ---- 岩：でこぼことクレーター ---------------------------------------------
export function rockGeo(seed = 1, detail = 10, { rough = 1, crater = 7 } = {}) {
  let s = seed * 7919 % 2147483647 || 1; const R = () => (s = (s * 16807) % 2147483647) / 2147483647;
  const w = Array.from({ length: 22 }, (_, i) => { const f = 1.1 * 1.21 ** i, d = V(R() - 0.5, R() - 0.5, R() - 0.5).normalize().multiplyScalar(f * (0.8 + R() * 0.5)); return [d.x, d.y, d.z, R() * TAU, 0.17 * rough / f ** 1.05]; });
  const cr = Array.from({ length: crater }, () => [V(R() - 0.5, R() - 0.5, R() - 0.5).normalize(), 0.16 + R() ** 2 * 0.5]);
  const sx = 0.78 + R() * 0.5, sy = 0.68 + R() * 0.4, sz = 0.75 + R() * 0.45;
  const f = v => { let h = 1; for (const [a, b, c, p, k] of w) h += Math.sin(v.x * a + v.y * b + v.z * c + p + Math.sin(v.y * a * 0.7 + p)) * k; for (const [c, r] of cr) { const x = Math.acos(Math.min(1, v.dot(c))) / r; if (x < 1.5) h += r * (x < 1 ? (x * x - 1) * 0.42 : 0) + r * 0.13 * Math.exp(-((x - 1) ** 2) * 22); } return h; };
  const g = new THREE.IcosahedronGeometry(1, detail), P = g.attributes.position, N = g.attributes.normal, v = V(), a = V(), b = V(), t = V(), u = V(), S = V(sx, sy, sz), e = 0.03;
  for (let i = 0; i < P.count; i++) {
    v.fromBufferAttribute(P, i).normalize(); (Math.abs(v.y) > 0.9 ? t.set(0, v.z, -v.y) : t.set(-v.z, 0, v.x)).normalize(); u.crossVectors(v, t).normalize();
    const p0 = v.clone().multiplyScalar(f(v)).multiply(S); a.copy(v).addScaledVector(t, e).normalize(); a.multiplyScalar(f(a)).multiply(S).sub(p0); b.copy(v).addScaledVector(u, e).normalize(); b.multiplyScalar(f(b)).multiply(S).sub(p0);
    P.setXYZ(i, p0.x, p0.y, p0.z); a.cross(b).normalize(); if (a.dot(v) < 0) a.negate(); N.setXYZ(i, a.x, a.y, a.z);
  }
  g.deleteAttribute('uv'); g.computeBoundingSphere(); return g;
}
// 岩の肌：模様を3方向から貼って、つなぎ目を出さない
export function rockMaterial(noise, o = {}) {
  const { color = 0x8a7f74, dark = 0x3a332d, scale = 0.42, bump = 1, spark = 0, haze = null, ...rest } = o;
  const m = new THREE.MeshStandardMaterial({ color, roughness: 0.94, metalness: 0.02, envMapIntensity: 0.5, ...rest });
  m.onBeforeCompile = sh => {
    Object.assign(sh.uniforms, { tN: { value: noise }, uDk: { value: new THREE.Color(dark) }, uSc: { value: scale }, uBp: { value: bump }, uSp: { value: spark }, uHz: { value: new THREE.Vector4(...(haze || [0, 0, 0, 0])) } });
    sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vOp;varying vec3 vOn;').replace('#include <begin_vertex>', `#include <begin_vertex>
      vOp=position;vOn=normal;
      #ifdef USE_INSTANCING
      vOp=position*length(instanceMatrix[0].xyz)+instanceMatrix[3].xyz*vec3(0.,0.,0.)+vec3(float(gl_InstanceID)*3.17);
      #endif`);
    sh.fragmentShader = sh.fragmentShader.replace('#include <common>', `#include <common>
      varying vec3 vOp;varying vec3 vOn;uniform sampler2D tN;uniform vec3 uDk;uniform float uSc,uBp,uSp;uniform vec4 uHz;
      vec4 tri(float s){vec3 w=pow(abs(normalize(vOn)),vec3(4.));w/=w.x+w.y+w.z;return texture2D(tN,vOp.zy*s)*w.x+texture2D(tN,vOp.xz*s+.37)*w.y+texture2D(tN,vOp.xy*s+.71)*w.z;}
      vec4 trj(float s){vec3 q=vOp*mat3(.36,.48,-.8,-.8,.6,0.,.48,.64,.6),n=normalize(vOn)*mat3(.36,.48,-.8,-.8,.6,0.,.48,.64,.6);vec3 w=pow(abs(n),vec3(4.));w/=w.x+w.y+w.z;return texture2D(tN,q.zy*s)*w.x+texture2D(tN,q.xz*s+.21)*w.y+texture2D(tN,q.xy*s+.53)*w.z;}`)
      .replace('#include <color_fragment>', `#include <color_fragment>
      vec4 ra=tri(uSc*.42),rb=trj(uSc*1.31),rc=tri(uSc*3.1);float rh=ra.r*.62+rb.g*.40+rb.b*.16+rc.b*.13;diffuseColor.rgb=mix(uDk,diffuseColor.rgb,smoothstep(.30,1.02,rh))*(.72+.4*ra.a+.2*rc.r);`)
      .replace('#include <normal_fragment_maps>', `#include <normal_fragment_maps>
      {vec3 px=dFdx(-vViewPosition),py=dFdy(-vViewPosition);float dx=dFdx(rh),dy=dFdy(rh);vec3 r1=cross(py,normal),r2=cross(normal,px);float dt=dot(px,r1);vec3 gd=sign(dt)*(dx*r1+dy*r2);normal=normalize(abs(dt)*normal-uBp*.22*gd);}`)
      .replace('#include <emissivemap_fragment>', `#include <emissivemap_fragment>
      totalEmissiveRadiance+=vec3(.7,.9,1.)*uSp*pow(rb.g*rb.b,7.)*14.;`)
      .replace('#include <opaque_fragment>', `float hz=1.-exp(-max(vViewPosition.z-30.,0.)*uHz.w);outgoingLight=mix(outgoingLight*(uHz.w>0.?.62:1.),uHz.rgb,hz);\n#include <opaque_fragment>`);
  };
  m.customProgramCacheKey = () => 'rock';
  return m;
}
