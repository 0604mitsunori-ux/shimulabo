import { THREE, createView } from '../../assets/three/sim3d.js';
import { animator, ease, clamp, lerp } from '../../assets/three/anim3d.js';
const $ = id => document.getElementById(id), PI = Math.PI, DEG = PI / 180;
const Q = new URLSearchParams(location.search);
const rnd = (s => () => { s = (Math.imul(s, 1664525) + 1013904223) >>> 0; return s / 4294967296; })(20261224);
const C3 = h => new THREE.Color(h);

// ---------------------------------------------------------------- 舞台
const NR = $('view').clientWidth < 480 ? 0.86 : 1, v = createView($('view'), {
  views: { persp: { tgt: [0, 0.5, 0.1], dist: 15.5 * NR, th: 0.72, ph: 0.66 }, top: { tgt: [0, 0, 0], dist: 15.5 * NR, th: 0, ph: 1.45 }, front: { tgt: [0, 0.6, 0.6], dist: 14.5 * NR, th: PI, ph: 0.5 } },
  camRow: '#camRow', bg: 0xe9ebe8, minDist: 3, maxDist: 34, near: 0.05, far: 200,
});
const { scene, sun, hemi, renderer, camera } = v, A = animator(v);
renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = 1.12;
{ // 映りこみと環境光：窓と天井の明かりだけの部屋から作る
  const e = new THREE.Scene(), box = (x, y, z, w, h, d, c, k, side) => { const m = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), new THREE.MeshBasicMaterial({ color: C3(c).multiplyScalar(k), side: side || THREE.FrontSide })); m.position.set(x, y, z); e.add(m); };
  box(0, 0, 0, 14, 7, 14, 0xe6dccb, 0.55, THREE.BackSide); box(-6.8, 0.6, 0, 0.1, 3.2, 10, 0xe4f0ff, 5); box(0, 3.4, 0, 6, 0.1, 6, 0xfff4e2, 2.2);
  scene.environment = new THREE.PMREMGenerator(renderer).fromScene(e, 0.03).texture;
}
hemi.intensity = 0.35; hemi.groundColor.set(0xc9b089);
sun.color.set(0xfff0d6); sun.intensity = 3.1; sun.position.set(-9, 8.2, -2.6); sun.target.position.set(0.4, 0, 0.6);
Object.assign(sun.shadow.camera, { left: -8, right: 8, top: 8, bottom: -8, near: 0.5, far: 30 }); sun.shadow.camera.updateProjectionMatrix();
sun.shadow.normalBias = 0.02; sun.shadow.bias = -0.0006; sun.shadow.radius = 4;
const M = (c, o = {}) => new THREE.MeshStandardMaterial({ color: c, roughness: 0.8, metalness: 0, envMapIntensity: 0.75, ...o });
const VC = (o = {}) => new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.62, envMapIntensity: 0.8, ...o });

// ---------------------------------------------------------------- 形を1つにまとめる（色は頂点につける）
function merge(parts) {
  const P = [], N = [], K = [], I = [];
  for (const [g, c, m] of parts) {
    if (m) g.applyMatrix4(m);
    const p = g.attributes.position, n = g.attributes.normal, o = P.length / 3, k = C3(c);
    for (let i = 0; i < p.count; i++) { P.push(p.getX(i), p.getY(i), p.getZ(i)); N.push(n.getX(i), n.getY(i), n.getZ(i)); K.push(k.r, k.g, k.b); }
    if (g.index) for (let i = 0; i < g.index.count; i++) I.push(g.index.getX(i) + o); else for (let i = 0; i < p.count; i++) I.push(i + o);
  }
  const G = new THREE.BufferGeometry();
  G.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); G.setAttribute('normal', new THREE.Float32BufferAttribute(N, 3)); G.setAttribute('color', new THREE.Float32BufferAttribute(K, 3)); G.setIndex(I); return G;
}
const T = (x, y, z, rx = 0, ry = 0, rz = 0, sx = 1, sy = 1, sz = 1) => new THREE.Matrix4().compose(new THREE.Vector3(x, y, z), new THREE.Quaternion().setFromEuler(new THREE.Euler(rx, ry, rz)), new THREE.Vector3(sx, sy, sz));
const V3 = (x, y, z) => new THREE.Vector3(x, y, z);
const tube = (pts, r, seg = 14, rad = 10) => new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts.map(p => V3(...p))), seg, r, rad);
const ball = (r, w = 18, h = 14) => new THREE.SphereGeometry(r, w, h);
const bx = (w, h, d) => new THREE.BoxGeometry(w, h, d);
const canvas = (w, h, f) => { const c = document.createElement('canvas'); c.width = w; c.height = h; f(c.getContext('2d'), w, h); return c; };
const tex = (c, rep) => { const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; if (rep) { t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(...rep); } return t; };
const wood = (base, planks, n = 1024, str = 1) => canvas(n, n, (g, w, h) => {
  const pw = w / planks;
  for (let p = 0; p < planks; p++) {
    let y = -rnd() * h * 0.4;
    while (y < h) {
      const L = h * (0.35 + rnd() * 0.35), k = 1 + (rnd() - 0.5) * 0.16 * str; g.fillStyle = `rgb(${base.map(q => Math.min(255, q * k) | 0)})`; g.fillRect(p * pw, y, pw, L);
      for (let i = 0; i < 26; i++) { const x = p * pw + rnd() * pw; g.strokeStyle = `rgba(${rnd() < 0.6 ? '96,58,24' : '255,232,190'},${(0.04 + rnd() * 0.09) * str})`; g.lineWidth = 0.6 + rnd() * 1.8; g.beginPath(); g.moveTo(x, y); g.bezierCurveTo(x + (rnd() - 0.5) * 9, y + L * 0.3, x + (rnd() - 0.5) * 9, y + L * 0.7, x + (rnd() - 0.5) * 6, y + L); g.stroke(); }
      g.fillStyle = 'rgba(70,42,16,.35)'; g.fillRect(p * pw, y, pw, 1.5); y += L;
    }
    g.fillStyle = 'rgba(70,42,16,.4)'; g.fillRect(p * pw, 0, 1.6, h);
  }
});

// ---------------------------------------------------------------- 設定
const LOCK = 0.45, BW = 3.6, BH = 1.2, BB = 0.8;              // ロッカーの奥行、黒板の幅・高さ・下のはしの高さ
const ROOM = { r64: ['8m×8m（64㎡）', 8, 8], r63: ['7m×9m（63㎡）', 7, 9] };
const GRADE = { g2: ['小2', 1.22], g4: ['小4', 1.34], g6: ['小6', 1.47], j2: ['中2', 1.58] };    // 令和6年度 学校保健統計の平均身長（男女の平均を丸めた値）
const DESK = { jnew: ['新JIS 65×45cm', 0.65, 0.45], jold: ['旧JIS 60×40cm', 0.60, 0.40] };
const LAY = { single: ['1人ずつ'], pair: ['2人組'], group: ['4人班'], u: ['コの字'] };
const S = { mode: 'seat', lay: 'single', n: 35, room: 'r64', grade: 'g4', desk: 'jnew', sel: 0, sit: false, size: 8, vis: 0.7, chalk: 'yellow', cvd: 'c', stand: 'none', paint: 'read', route: 'all', reach: 1.2, sec: 10, eye: 'all' };

// ---------------------------------------------------------------- 机のならべ方（前が -z、窓が -x）
function layout(kind, n) {
  const [, W, D] = ROOM[S.room], [, dw, dd] = DESK[S.desk], seats = [], out = { kind, seats, W, D, dw, dd };
  const rowsFit = (R, unit, gapDef, gapMin) => { // 前後の割りふり：教壇側の空き f、後ろの通り道 r、列の間 g
    let f = 1.9, r = 0.95, g = gapDef; const need = () => f + r + LOCK + R * unit + (R - 1) * g;
    if (need() > D) f = Math.max(1.0, f - (need() - D)); if (need() > D) r = Math.max(0.5, r - (need() - D)); if (need() > D && R > 1) g = Math.max(gapMin, g - (need() - D) / (R - 1));
    if (need() < D) { const e = D - need(); f += Math.min(0.3, e * 0.4); if (R > 1) g = Math.min(gapDef + 0.15, g + (D - need()) * 0.5 / (R - 1)); r += D - need(); }
    return { f, r, g, over: need() - D };
  };
  if (kind === 'single' || kind === 'pair') {
    const per = kind === 'pair' ? 2 : 1, bw = per * dw, max = Math.floor((W - 0.45) / (bw + 0.45));
    let B = max; for (let b = per === 2 ? 3 : 4; b <= max; b++) if (Math.ceil(n / (b * per)) <= 5) { B = b; break; }
    const R = Math.ceil(n / (B * per)), q = rowsFit(R, dd, 0.5, 0.42), gx = (W - B * bw) / (B + 1);
    for (let i = 0; i < n; i++) { const r = Math.floor(i / (B * per)), c = i % (B * per), b = Math.floor(c / per); seats.push({ x: -W / 2 + gx * (b + 1) + bw * b + dw * (c % per + 0.5), z: -D / 2 + q.f + r * (dd + q.g) + dd / 2, ry: 0, row: r + 1, col: c + 1 }); }
    out.aisle = gx; out.aisles = Array.from({ length: B + 1 }, (_, b) => -W / 2 + gx * (b + 0.5) + bw * b);
    out.zf = -D / 2 + q.f - 0.45; out.zb = -D / 2 + q.f + R * dd + (R - 1) * q.g + 0.5 + Math.min(0.4, (q.r - 0.5) / 2 + 0.02); out.name = B * per + '列×' + R + '段'; out.front = q.f;
  } else if (kind === 'group') {
    const G = Math.ceil(n / 4), three = 4 * G - n, cs = 0.45, gw = 2 * dd + 2 * cs, gl = 2 * dw; let B = Math.max(1, Math.floor((W - 0.3) / (gw + 0.3)));
    const R = Math.ceil(G / B), q = rowsFit(R, gl, 0.55, 0.2), gx = (W - B * gw) / (B + 1);
    for (let k = 0, i = 0; k < G; k++) { const r = Math.floor(k / B), last = r === R - 1 ? G - B * (R - 1) : B, c = k % B, cx = last === B ? -W / 2 + gx * (c + 1) + gw * (c + 0.5) : (c - (last - 1) / 2) * (gw + gx), cz = -D / 2 + q.f + r * (gl + q.g) + gl / 2, m = k >= G - three ? 3 : 4;
      for (let j = 0; j < m; j++, i++) { const s = j % 2 ? 1 : -1; seats.push({ x: cx + s * dd / 2, z: cz + (j < 2 ? -1 : 1) * dw / 2 * (m === 3 && j === 2 ? 1 : 1), ry: s < 0 ? -PI / 2 : PI / 2, g: k + 1 }); } }
    out.aisle = Math.min(gx, R > 1 ? q.g : 9); out.aisles = Array.from({ length: B + 1 }, (_, b) => -W / 2 + gx * (b + 0.5) + gw * b); out.zf = -D / 2 + q.f - 0.45; out.zb = Math.min(D / 2 - LOCK - 0.25, -D / 2 + q.f + R * gl + (R - 1) * q.g + 0.3); out.name = G + '班'; out.front = q.f;
  } else {
    const xo = W / 2 - 0.55 - dd / 2, xi = xo - dd - 0.45, zo = D / 2 - LOCK - 0.5 - dd / 2, zi = zo - dd - 0.45, z0 = -D / 2 + 1.45, z1 = zi - dd / 2 - 0.3, k = Math.floor((z1 - z0) / dw + 1e-6), mi = Math.floor(2 * (xi + dd / 2) / dw), mo = Math.floor(2 * (xo + dd / 2) / dw);
    const side = (x, m) => { const a = []; for (let i = 0; i < m; i++) { const z = z1 - dw * (Math.floor(i / 2) + 0.5), s = i % 2 ? 1 : -1; a.push({ x: s * x, z, ry: s < 0 ? -PI / 2 : PI / 2 }); } return a; }, back = (z, m) => Array.from({ length: m }, (_, i) => ({ x: (i - (m - 1) / 2) * dw, z, ry: 0 }));
    let rest = n; const take = c => { const m = Math.min(rest, c); rest -= m; return m; };
    const a = take(2 * k), b = take(mi), c = take(mo), d = take(2 * k); seats.push(...side(xi, a), ...back(zi, b), ...back(zo, c), ...side(xo, d)); out.short = rest;
    out.aisle = 2 * (xi - dd / 2); out.inner = { x: xi - dd / 2 - 0.4, z: zi - dd / 2 - 0.4 }; out.zf = z0 - 0.35; out.zb = out.inner.z; out.aisles = [-out.inner.x, 0, out.inner.x]; out.name = d ? '二重のコの字' : 'コの字'; out.front = 1.45;
  }
  return out;
}

// ---------------------------------------------------------------- 教室のいれもの
let room = null; const boardCv = canvas(2048, 683, () => {}), boardTex = tex(boardCv); let boardMesh, ceilG;
const floorTex = tex(wood([214, 170, 116], 8, 1024, 1)), doorTex = tex(wood([206, 160, 108], 2, 512, 0.8)), lockTex = tex(wood([222, 186, 136], 3, 512, 0.7));
function buildRoom() {
  if (room) { scene.remove(room); room.traverse(o => { if (o.geometry) o.geometry.dispose(); }); }
  const [, W, D] = ROOM[S.room], H = 3.0; room = new THREE.Group(); scene.add(room); ceilG = new THREE.Group(); room.add(ceilG);
  const add = (g, m, x, y, z, o = {}) => { const k = new THREE.Mesh(g, m); k.position.set(x, y, z); if (o.ry) k.rotation.y = o.ry; if (o.rx) k.rotation.x = o.rx; k.castShadow = !!o.cast; k.receiveShadow = o.recv !== false; (o.p || room).add(k); return k; };
  floorTex.wrapS = floorTex.wrapT = THREE.RepeatWrapping; floorTex.repeat.set(W / 1.6, D / 2.6);
  add(new THREE.PlaneGeometry(W, D), new THREE.MeshStandardMaterial({ map: floorTex, roughness: 0.42, envMapIntensity: 0.7 }), 0, 0, 0, { rx: -PI / 2 });
  const gr = add(new THREE.PlaneGeometry(60, 60), M(0xdfe2dc, { envMapIntensity: 0.6 }), 0, -0.06, 0, { rx: -PI / 2 }); gr.receiveShadow = false;
  const wallM = () => new THREE.MeshStandardMaterial({ color: 0xfbf8f0, roughness: 0.95, envMapIntensity: 1.15, side: THREE.FrontSide, shadowSide: THREE.DoubleSide });
  const wall = (w, holes, x, z, ry) => { const s = new THREE.Shape([[-w / 2, 0], [w / 2, 0], [w / 2, H], [-w / 2, H]].map(p => new THREE.Vector2(...p))); for (const [a, b, c, d] of holes) s.holes.push(new THREE.Path([[a, b], [a, d], [c, d], [c, b]].map(p => new THREE.Vector2(...p)))); return add(new THREE.ShapeGeometry(s), wallM(), x, 0, z, { ry, cast: true }); };
  wall(W, [], 0, -D / 2, 0); wall(W, [], 0, D / 2, PI);
  // 窓の壁（左）：柱の間に大きな窓を3つ
  const wn = 3, ww = (D - 0.5 * (wn + 1)) / wn, holes = []; for (let i = 0; i < wn; i++) { const a = -D / 2 + 0.5 + i * (ww + 0.5); holes.push([a, 0.85, a + ww, 2.55]); }
  wall(D, holes, -W / 2, 0, PI / 2);
  const fr = [], AL = 0xc9ced2; for (const [a, b, c, d] of holes) { const x0 = -W / 2, zc = -(a + c) / 2; fr.push([bx(0.07, 0.05, c - a), AL, T(x0, b, zc)], [bx(0.07, 0.05, c - a), AL, T(x0, d, zc)], [bx(0.07, d - b, 0.05), AL, T(x0, (b + d) / 2, -a)], [bx(0.07, d - b, 0.05), AL, T(x0, (b + d) / 2, -c)], [bx(0.06, d - b, 0.05), AL, T(x0, (b + d) / 2, zc)], [bx(0.05, 0.035, c - a), AL, T(x0, b + 0.55, zc)]);
    add(new THREE.PlaneGeometry(c - a, d - b), new THREE.MeshBasicMaterial({ map: skyTex(), toneMapped: false }), x0 - 0.04, (b + d) / 2, zc, { ry: PI / 2, recv: false });
    for (const s of [0, 1]) { const g = new THREE.PlaneGeometry(0.34, 1.85, 18, 1), p = g.attributes.position; for (let q = 0; q < p.count; q++) p.setZ(q, Math.sin(p.getX(q) * 74) * 0.022); g.computeVertexNormals(); add(g, M(0xefe0bd, { side: THREE.DoubleSide, roughness: 1 }), x0 + 0.09, 1.68, s ? -a - 0.17 : -c + 0.17, { ry: PI / 2, cast: true }); } }
  add(merge(fr), VC({ roughness: 0.4, metalness: 0.3 }), 0, 0, 0);
  // 廊下側の壁（右）：引き戸2つと高い窓
  wall(D, [], W / 2, 0, -PI / 2);
  for (const z of [-D / 2 + 1.15, D / 2 - 1.15]) { add(bx(0.05, 2.02, 1.5), M(0xffffff, { map: doorTex, roughness: 0.55 }), W / 2 - 0.025, 1.01, z); add(new THREE.PlaneGeometry(0.5, 0.7), M(0xdbe8ee, { roughness: 0.15, envMapIntensity: 1.2 }), W / 2 - 0.053, 1.5, z - 0.36, { ry: -PI / 2 }); add(new THREE.PlaneGeometry(0.5, 0.7), M(0xdbe8ee, { roughness: 0.15, envMapIntensity: 1.2 }), W / 2 - 0.053, 1.5, z + 0.36, { ry: -PI / 2 }); add(bx(0.052, 2.02, 0.02), M(0x8a6a45), W / 2 - 0.028, 1.01, z); }
  add(new THREE.PlaneGeometry(D - 4.2, 0.95), new THREE.MeshStandardMaterial({ map: worksTex('board'), roughness: 0.9 }), W / 2 - 0.01, 1.55, 0, { ry: -PI / 2 });
  // 黒板
  const zf = -D / 2; boardMesh = add(new THREE.PlaneGeometry(BW, BH), new THREE.MeshStandardMaterial({ map: boardTex, roughness: 0.92, envMapIntensity: 1.0 }), 0, BB + BH / 2, zf + 0.045);
  const F = 0xc7a273; add(merge([[bx(BW + 0.12, 0.06, 0.07), F, T(0, BB + BH + 0.03, 0)], [bx(BW + 0.12, 0.05, 0.12), F, T(0, BB - 0.025, 0.03)], [bx(0.06, BH, 0.07), F, T(-BW / 2 - 0.03, BB + BH / 2, 0)], [bx(0.06, BH, 0.07), F, T(BW / 2 + 0.03, BB + BH / 2, 0)], [bx(0.13, 0.045, 0.055), 0x3f6fb0, T(1.2, BB + 0.025, 0.05)], [bx(0.13, 0.045, 0.055), 0xc94f4f, T(1.38, BB + 0.025, 0.05)], [bx(0.07, 0.014, 0.014), 0xffffff, T(0.3, BB + 0.008, 0.05)], [bx(0.07, 0.014, 0.014), 0xffe45c, T(0.42, BB + 0.008, 0.05)]]), VC(), 0, 0, zf + 0.04, { cast: true });
  const ck = add(new THREE.CylinderGeometry(0.17, 0.17, 0.05, 40), [M(0x4a4f55), new THREE.MeshStandardMaterial({ map: clockTex(), roughness: 0.5 }), M(0x4a4f55)], 0, 2.55, zf + 0.03, { rx: PI / 2 }); ck.rotation.y = PI / 2; ck.rotation.set(PI / 2, PI / 2, 0);
  add(bx(0.3, 0.22, 0.12), M(0xb99a6e), 1.05, 2.6, zf + 0.06);                                       // スピーカー
  add(bx(0.9, 0.95, 0.45), M(0xffffff, { map: lockTex, roughness: 0.6 }), -W / 2 + 0.95, 0.475, zf + 0.95, { cast: true });   // 教卓（窓側へ寄せて置く）
  // 後ろのロッカーと掲示
  const lk = [], cols = Math.floor((W - 0.3) / 0.36), lw = cols * 0.36, LW = 0xe0bd8a; for (let r = 0; r <= 3; r++) lk.push([bx(lw, 0.025, LOCK), LW, T(0, 0.04 + r * 0.3, 0)]); for (let c = 0; c <= cols; c++) lk.push([bx(0.025, 0.92, LOCK), LW, T(-lw / 2 + c * 0.36, 0.49, 0)]); lk.push([bx(lw, 0.92, 0.02), 0xc79f6b, T(0, 0.49, LOCK / 2 - 0.01)]);
  const bag = [0x9c2f35, 0x2b3a5a, 0x7a4b2c, 0x3c7f8a, 0x8a5fa0, 0x26282c, 0xc26a7c, 0x5f7f3a]; for (let r = 0; r < 3; r++) for (let c = 0; c < cols; c++) if (rnd() < 0.86) { const g = new THREE.CapsuleGeometry(0.085, 0.1, 4, 10); lk.push([g, bag[rnd() * bag.length | 0], T(-lw / 2 + (c + 0.5) * 0.36, 0.175 + r * 0.3, -0.03, 0, 0, PI / 2, 1.25, 1, 1.5)]); }
  add(merge(lk), VC(), 0, 0, D / 2 - LOCK / 2, { cast: true });
  add(new THREE.PlaneGeometry(W - 1.2, 1.15), new THREE.MeshStandardMaterial({ map: worksTex('art'), roughness: 0.9 }), 0, 1.72, D / 2 - 0.01, { ry: PI });
  // 天井：下から見たときだけ見える。上からは見えないが、日ざしはさえぎる
  add(new THREE.PlaneGeometry(W, D), M(0xf6f4ee, { envMapIntensity: 0.9, emissive: 0xfff6e8, emissiveIntensity: 0.28 }), 0, H, 0, { rx: PI / 2, p: ceilG });
  for (const x of [-W / 4, W / 4]) for (const z of [-D / 4, D / 4 - 0.2]) add(bx(0.26, 0.05, 1.7), new THREE.MeshBasicMaterial({ color: 0xffffff }), x, H - 0.03, z, { p: ceilG, recv: false });
  const sh = add(new THREE.PlaneGeometry(W + 0.3, D + 0.3), new THREE.MeshBasicMaterial({ colorWrite: false, depthWrite: false, side: THREE.DoubleSide }), 0, H + 0.01, 0, { rx: PI / 2, cast: true }); sh.receiveShadow = false;
  lW.at(-W / 2, 2.75, 0); lC.at(W / 2, 2.75, 0); lB.at(0, 2.35, D / 2);
}
let _sky; function skyTex() { return _sky ||= tex(canvas(256, 256, (g, w, h) => { const q = g.createLinearGradient(0, 0, 0, h); q.addColorStop(0, '#a9d3f3'); q.addColorStop(0.62, '#e6f3fb'); q.addColorStop(0.63, '#b9cf9f'); q.addColorStop(1, '#8fb17c'); g.fillStyle = q; g.fillRect(0, 0, w, h); for (let i = 0; i < 16; i++) { g.fillStyle = `rgba(255,255,255,${0.25 + rnd() * 0.3})`; g.beginPath(); g.ellipse(rnd() * w, 30 + rnd() * 90, 18 + rnd() * 34, 6 + rnd() * 9, 0, 0, 7); g.fill(); } for (let i = 0; i < 12; i++) { g.fillStyle = ['#6f9a63', '#7fa96f', '#5f8a58'][i % 3]; g.beginPath(); g.arc(i * 24, 172 + rnd() * 10, 16 + rnd() * 12, 0, 7); g.fill(); } })); }
let _ck; function clockTex() { return _ck ||= tex(canvas(256, 256, (g, w) => { g.fillStyle = '#fbfaf6'; g.fillRect(0, 0, w, w); g.translate(128, 128); g.fillStyle = '#222'; g.font = '700 30px sans-serif'; g.textAlign = 'center'; g.textBaseline = 'middle'; for (let i = 1; i <= 12; i++) { const a = i * PI / 6; g.fillText(i, Math.sin(a) * 96, -Math.cos(a) * 96); } g.lineCap = 'round'; const hd = (a, l, t) => { g.lineWidth = t; g.beginPath(); g.moveTo(0, 0); g.lineTo(Math.sin(a) * l, -Math.cos(a) * l); g.stroke(); }; hd((10 + 10 / 60) * PI / 6, 54, 9); hd(10 * PI / 30, 82, 6); })); }
const _wk = {}; function worksTex(k) { return _wk[k] ||= tex(canvas(1024, 256, (g, w, h) => {
  g.fillStyle = k === 'art' ? '#cfe0d2' : '#d9c7a4'; g.fillRect(0, 0, w, h); const pal = ['#ef8d6b', '#f4c55a', '#6fb1a8', '#6a8fc7', '#d987a6', '#9bbf6a'];
  if (k === 'art') for (let r = 0; r < 2; r++) for (let c = 0; c < 14; c++) { const x = 14 + c * 72, y = 12 + r * 122; g.fillStyle = '#fffdf6'; g.fillRect(x, y, 60, 106); g.fillStyle = pal[rnd() * 6 | 0]; g.globalAlpha = 0.85; g.beginPath(); g.arc(x + 18 + rnd() * 24, y + 30 + rnd() * 20, 9 + rnd() * 11, 0, 7); g.fill(); g.fillStyle = pal[rnd() * 6 | 0]; g.fillRect(x + 5, y + 66, 50, 22 + rnd() * 12); g.globalAlpha = 1; }
  else for (let i = 0; i < 9; i++) { const x = 20 + i * 112, hh = 120 + rnd() * 80; g.fillStyle = ['#fffdf6', '#eaf4fb', '#fdf1dc'][i % 3]; g.fillRect(x, 24, 92, hh); g.fillStyle = pal[i % 6]; g.fillRect(x + 8, 34, 76, 16); g.fillStyle = 'rgba(60,60,60,.35)'; for (let y = 62; y < 24 + hh - 10; y += 14) g.fillRect(x + 8, y, 40 + rnd() * 34, 4); } })); }
const lW = v.label('窓側', [0, 0, 0], { sub: true }), lC = v.label('廊下側', [0, 0, 0], { sub: true }), lB = v.label('教室の後ろ', [0, 0, 0], { sub: true });

// ---------------------------------------------------------------- 黒板の字
const CH = { white: ['白', '#f5f5ee'], yellow: ['黄', '#ffe15a'], red: ['赤', '#e0566a'], blue: ['青', '#5aa3e6'], green: ['緑', '#63b56f'] }, BG = '#22503f';
const FONT = '"UD Digi Kyokasho N-R","UD デジタル 教科書体 N-R","Klee One","YuKyokasho","Hiragino Maru Gothic ProN","Meiryo",sans-serif';
let sampleAt = null;
function drawBoard() {
  const g = boardCv.getContext('2d'), w = boardCv.width, h = boardCv.height, cm = w / 360; g.setTransform(1, 0, 0, 1, 0, 0); g.globalAlpha = 1;
  g.fillStyle = BG; g.fillRect(0, 0, w, h); let s = 7; const R = () => { s = (Math.imul(s, 1664525) + 1013904223) >>> 0; return s / 4294967296; };
  for (let i = 0; i < 90; i++) { g.strokeStyle = `rgba(235,245,235,${0.008 + R() * 0.018})`; g.lineWidth = 10 + R() * 46; g.beginPath(); const y = R() * h, x = R() * w; g.moveTo(x, y); g.quadraticCurveTo(x + 150, y + (R() - 0.5) * 90, x + 330 * R() + 80, y + (R() - 0.5) * 60); g.stroke(); }
  const z = S.size, px = z * cm, lh = px * 1.45, W1 = CH.white[1], K = CH[S.chalk][1], x0 = 12 * cm; let y = 9 * cm + px;
  const t = (str, x, yy, c, bold) => { g.font = `${bold ? 700 : 500} ${px}px ${FONT}`; g.fillStyle = c; g.fillText(str, x, yy); g.strokeStyle = c; g.lineWidth = px * 0.035; g.strokeText(str, x, yy); return g.measureText(str).width; };
  const fit = [['めあて', '三角形の面積の求め方を考えよう', 1], ['予想', '四角形の半分になりそう', 0], ['考え方', '同じ三角形を2つ合わせる', 0], ['まとめ', '底辺×高さ÷2', 2], ['練習', '教科書 34ページ', 0], ['ふり返り', '図にかくと分かりやすい', 0]];
  sampleAt = null; let lines = 0;
  for (const [a, b, k] of fit) { if (y + 4 * cm > h) break; const aw = t(a, x0, y, W1); g.strokeStyle = k ? K : 'rgba(245,245,238,.55)'; g.lineWidth = k ? 1.1 * cm : 0.5 * cm; g.strokeRect(x0 - 2 * cm, y - px * 0.98, aw + 4 * cm, px * 1.25); const bx0 = x0 + aw + 7 * cm; t(b, bx0, y, k === 2 ? K : W1, k === 2); if (k === 2) { const bw = g.measureText(b).width; g.fillStyle = K; g.fillRect(bx0, y + px * 0.2, bw, 0.9 * cm); sampleAt = [bx0, y, bw, px]; } if (k === 1 && !sampleAt) sampleAt = [bx0, y, px * 6, px]; y += lh; lines++; }
  const cs = Math.floor(336 / z), ls = Math.floor((120 - 6) / (z * 1.45)); S.cap = [cs, ls];
  { const gx = 292 * cm, gy = 88 * cm; g.strokeStyle = W1; g.lineWidth = 0.8 * cm; g.beginPath(); g.moveTo(gx - 30 * cm, gy); g.lineTo(gx + 30 * cm, gy); g.lineTo(gx - 8 * cm, gy - 34 * cm); g.closePath(); if (z <= 11) { g.stroke(); g.setLineDash([2 * cm, 2 * cm]); g.strokeStyle = K; g.beginPath(); g.moveTo(gx - 8 * cm, gy - 34 * cm); g.lineTo(gx - 8 * cm, gy); g.stroke(); g.setLineDash([]); } }
  boardTex.needsUpdate = true;
}

// ---------------------------------------------------------------- 子ども（身長1.40mで作り、身長に合わせて拡大する。前は -z）
const HB = 1.40, SKIN = 0xf2c6a4, MAXN = 40;
const legsG = merge([-1, 1].map(s => [tube([[s * 0.07, 0.40, 0.03], [s * 0.08, 0.415, -0.12], [s * 0.083, 0.40, -0.27], [s * 0.083, 0.30, -0.315], [s * 0.083, 0.09, -0.30]], 0.052, 20), 0xffffff]));
const latheT = new THREE.LatheGeometry([[0, 0.355], [0.115, 0.36], [0.135, 0.41], [0.122, 0.50], [0.130, 0.60], [0.146, 0.69], [0.142, 0.735], [0.112, 0.775], [0.055, 0.80], [0, 0.805]].map(p => new THREE.Vector2(...p)), 28); latheT.applyMatrix4(T(0, 0, 0, 0, 0, 0, 1.06, 1, 0.70)); latheT.computeVertexNormals();
const shirtG = merge([[latheT, 0xffffff], ...[-1, 1].map(s => [tube([[s * 0.125, 0.745, 0], [s * 0.178, 0.68, -0.02], [s * 0.195, 0.585, -0.10], [s * 0.15, 0.622, -0.22], [s * 0.10, 0.632, -0.28]], 0.037, 22), 0xffffff]), ...[-1, 1].map(s => [ball(0.052), 0xffffff, T(s * 0.128, 0.735, 0)])]);
const extraG = merge([[new THREE.CylinderGeometry(0.036, 0.042, 0.09, 14), SKIN, T(0, 0.825, -0.004)], ...[-1, 1].flatMap(s => [[ball(0.034), SKIN, T(s * 0.09, 0.636, -0.305, 0, 0, 0, 0.85, 0.6, 1.15)], [ball(0.05), 0xfafafa, T(s * 0.083, 0.045, -0.335, 0, 0, 0, 0.9, 0.8, 1.7)], [ball(0.05, 14, 8), 0xd9574a, T(s * 0.083, 0.048, -0.39, 0, 0, 0, 0.92, 0.78, 0.7)]])]);
const NECK = 0.86;                                                                                    // 頭は首のつけ根（この高さ）で向きを変える
const hd = ball(0.1, 30, 24); { const p = hd.attributes.position; for (let i = 0; i < p.count; i++) { const y = p.getY(i) / 0.1, k = y < 0 ? 1 - 0.18 * y * y : 1; p.setXYZ(i, p.getX(i) * 0.86 * k, p.getY(i) * 1.13, p.getZ(i) * 0.95 * k); } hd.computeVertexNormals(); }
const eyeY = 0.142, headG = merge([[hd, SKIN, T(0, 0.13, 0)], ...[-1, 1].flatMap(s => [[ball(0.0098, 12, 10), 0x2a1d17, T(s * 0.031, eyeY, -0.0875, 0, 0, 0, 0.85, 1.25, 0.5)], [ball(0.018, 12, 8), SKIN, T(s * 0.086, 0.128, 0.004, 0, 0, 0, 0.55, 1.1, 0.8)], [ball(0.013, 12, 8), 0xf0a793, T(s * 0.047, 0.112, -0.0775, 0, s * -0.5, 0, 1, 0.65, 0.3)]]), [ball(0.008, 10, 8), 0xe9b592, T(0, 0.126, -0.096)], [tube([[-0.014, 0.100, -0.0865], [0, 0.0955, -0.0905], [0.014, 0.100, -0.0865]], 0.0024, 8, 6), 0xa9574a]]);
const capHair = (ph, tilt, sx, sy, sz, dy) => { const g = new THREE.SphereGeometry(0.1, 30, 18, 0, PI * 2, 0, ph); g.applyMatrix4(T(0, 0.137 + dy, 0.006, tilt, 0, 0, sx, sy, sz)); return g; };
const hairA = merge([[capHair(PI * 0.54, 0.50, 0.95, 1.18, 1.06, 0.002), 0xffffff], [tube([[-0.07, 0.200, -0.062], [-0.02, 0.196, -0.093], [0.035, 0.204, -0.088], [0.072, 0.200, -0.058]], 0.0165, 14, 8), 0xffffff]]);
const hairB = merge([[capHair(PI * 0.62, 0.62, 0.99, 1.19, 1.10, 0.002), 0xffffff], [tube([[-0.076, 0.196, -0.056], [-0.03, 0.199, -0.090], [0.03, 0.199, -0.090], [0.076, 0.196, -0.056]], 0.0175, 14, 8), 0xffffff], ...[-1, 1].map(s => [tube([[s * 0.083, 0.17, -0.018], [s * 0.093, 0.11, -0.012], [s * 0.086, 0.052, 0.0]], 0.022, 10, 8), 0xffffff]), [ball(0.085, 20, 14), 0xffffff, T(0, 0.085, 0.032, 0, 0, 0, 1.06, 0.92, 0.82)]]);
const bookG = merge([[bx(0.30, 0.008, 0.21), 0xfdfcf6, T(0, 0, 0, 0, 0.06)], [bx(0.004, 0.0095, 0.21), 0xcfd6dc, T(0, 0, 0, 0, 0.06)], [bx(0.18, 0.012, 0.055), 0x4f8fb5, T(0.19, 0.002, -0.14, 0, 0.1)], [new THREE.CylinderGeometry(0.0038, 0.0038, 0.15, 8), 0x3b8f5a, T(0.05, 0.012, 0.02, PI / 2, 0, 0.5)]]);
const chairG = (() => { const w = 0xd9a86a, f = 0x9aa2a8; return merge([[bx(0.34, 0.018, 0.33), w, T(0, 0.35, 0)], [bx(0.34, 0.15, 0.016), w, T(0, 0.63, 0.175, 0.12)], ...[-1, 1].flatMap(s => [[new THREE.CylinderGeometry(0.011, 0.011, 0.35, 8), f, T(s * 0.15, 0.175, -0.13)], [new THREE.CylinderGeometry(0.011, 0.011, 0.70, 8), f, T(s * 0.15, 0.35, 0.155)], [bx(0.02, 0.02, 0.30), f, T(s * 0.15, 0.10, 0.01)]])]); })();
const deskFrame = (() => { const f = 0x9aa2a8, a = []; for (const s of [-1, 1]) for (const q of [-1, 1]) a.push([new THREE.CylinderGeometry(0.012, 0.012, 0.98, 8), f, T(s * 0.44, 0.49, q * 0.42)]); a.push([bx(0.86, 0.11, 0.80), 0xb9c0c5, T(0, 0.90, 0.02)]); for (const s of [-1, 1]) a.push([bx(0.02, 0.02, 0.84), f, T(s * 0.44, 0.08, 0)]); a.push([bx(0.88, 0.02, 0.02), f, T(0, 0.2, -0.42)]); return merge(a); })();
const inst = (g, m, cast = true) => { const k = new THREE.InstancedMesh(g, m, MAXN); k.castShadow = cast; k.receiveShadow = true; k.frustumCulled = false; k.instanceMatrix.setUsage(THREE.DynamicDrawUsage); scene.add(k); return k; };
const WOODC = '#e3bd86', topTex = tex(wood([244, 242, 238], 1, 256, 0.45)), I = {
  top: inst(bx(1, 1, 1), M(0xffffff, { map: topTex, roughness: 0.45 })), frame: inst(deskFrame, VC({ metalness: 0.35, roughness: 0.4 })), chair: inst(chairG, VC({ metalness: 0.1, roughness: 0.5 })), book: inst(bookG, VC(), false),
  legs: inst(legsG, VC({ roughness: 0.95 })), shirt: inst(shirtG, VC({ roughness: 0.95 })), extra: inst(extraG, VC({ roughness: 0.65 })), head: inst(headG, VC({ roughness: 0.6 })), hairA: inst(hairA, VC({ roughness: 0.55 })), hairB: inst(hairB, VC({ roughness: 0.55 })) };
const blobT = tex(canvas(64, 64, g => { const q = g.createRadialGradient(32, 32, 2, 32, 32, 32); q.addColorStop(0, 'rgba(40,22,6,.55)'); q.addColorStop(0.55, 'rgba(40,22,6,.28)'); q.addColorStop(1, 'rgba(40,22,6,0)'); g.fillStyle = q; g.fillRect(0, 0, 64, 64); }));
{ const g = new THREE.PlaneGeometry(1, 1); g.rotateX(-PI / 2); I.blob = inst(g, new THREE.MeshBasicMaterial({ map: blobT, transparent: true, depthWrite: false }), false); I.blob.receiveShadow = false; I.blob.renderOrder = 1; }
const kids = Array.from({ length: MAXN }, (_, i) => { const nrm = (rnd() + rnd() + rnd() - 1.5) / 0.5; return { h: 1 + clamp(nrm, -1.9, 1.9) * 0.043, long: rnd() < 0.5, x: 0, z: 0, ry: 0, k: 0, turn: 0, sw: (rnd() - 0.5) * 0.16, ph: rnd() * 6 }; });
{ const sc = [0xf1efe8, 0x6e93b8, 0xe2a24b, 0x7fa786, 0xc9736a, 0x4c5f7d, 0xb9a6cf, 0xe8d8b0, 0x5b9aa0, 0xd98fa0], pc = [0x39445a, 0x5a4a3c, 0x2f3338, 0x6f7f92, 0x8a7a5f], hc = [0x1d1512, 0x2a1c15, 0x33221a, 0x17120f];
  for (let i = 0; i < MAXN; i++) { I.shirt.setColorAt(i, C3(sc[rnd() * sc.length | 0])); I.legs.setColorAt(i, C3(pc[rnd() * pc.length | 0])); const h = C3(hc[rnd() * hc.length | 0]); I.hairA.setColorAt(i, h); I.hairB.setColorAt(i, h); I.top.setColorAt(i, C3(WOODC)); } }
const topCol = kids.map(() => C3(WOODC)), topGoal = kids.map(() => C3(WOODC));
let L = null, Havg = 1.34; const deskH = () => 0.43 * Havg;                                           // 机の高さは身長の約0.43倍（座面＝身長の1/4＋差尺）として作図
const _m = new THREE.Matrix4(), _q = new THREE.Quaternion(), _e = new THREE.Euler(), _p = V3(), _s = V3(), UPY = V3(0, 1, 0);
const bodyOff = () => L.dd / 2 + 0.16;
function place(t) {
  const [, dw, dd] = DESK[S.desk], dh = deskH();
  kids.forEach((k, i) => {
    const f = [-Math.sin(k.ry), -Math.cos(k.ry)], s = k.h * Havg / HB * Math.max(0.0001, k.k), bo = dd / 2 + 0.16, px = k.x - f[0] * bo, pz = k.z - f[1] * bo, q = _q.setFromAxisAngle(UPY, k.ry), g = Math.max(0.0001, k.k);
    const set = (I0, x, y, z, sx, sy, sz, qq = q) => I0.setMatrixAt(i, _m.compose(_p.set(x, y, z), qq, _s.set(sx, sy, sz)));
    set(I.top, k.x, dh - 0.011, k.z, (dw - 0.02) * g, 0.022 * g, (dd - 0.02) * g); set(I.frame, k.x, 0, k.z, dw * g, (dh - 0.02) * g, dd * g); set(I.blob, k.x - f[0] * 0.18, 0.004, k.z - f[1] * 0.18, (dw + 0.45) * g, 1, (dd + 0.75) * g);
    set(I.book, k.x - f[0] * 0.03, dh + 0.005, k.z - f[1] * 0.03, g, g, g);
    const cs = Havg / HB * g; set(I.chair, px - f[0] * 0.02, 0, pz - f[1] * 0.02, cs, cs, cs);
    const own = i === S.sel && fp.on && fp.who === 'kid' && fp.k > 0.55 ? 0.0001 : 1;
    set(I.legs, px, 0, pz, s, s, s); set(I.shirt, px, 0, pz, s, s, s); set(I.extra, px, 0, pz, s, s, s);
    const rel = clamp(k.turn, -1.25, 1.25) + Math.sin(t * 0.7 + k.ph) * 0.035, pit = S.mode === 'walk' ? -0.42 : k.pit || 0.05; _e.set(pit, k.ry + rel, 0, 'YXZ'); const qh = new THREE.Quaternion().setFromEuler(_e), hs = s * own;
    set(I.head, px, NECK * s, pz, hs, hs, hs, qh); set(I.hairA, px, NECK * s, pz, k.long ? 0.0001 : hs, k.long ? 0.0001 : hs, k.long ? 0.0001 : hs, qh); set(I.hairB, px, NECK * s, pz, k.long ? hs : 0.0001, k.long ? hs : 0.0001, k.long ? hs : 0.0001, qh);
    topCol[i].lerp(topGoal[i], 0.14); I.top.setColorAt(i, topCol[i]);
  });
  for (const k in I) I[k].instanceMatrix.needsUpdate = true; I.top.instanceColor.needsUpdate = true;
}

// ---------------------------------------------------------------- 先生
const teacher = new THREE.Group(); scene.add(teacher); const TH = 1.63, tch = {};
{ const jk = 0x3d6b7d, sk = 0x3a3f49, m = VC({ roughness: 0.9 }), part = (g, x, y, z) => { const o = new THREE.Mesh(g, m); o.castShadow = true; o.position.set(x, y, z); teacher.add(o); return o; };
  const lt = new THREE.LatheGeometry([[0, 0.80], [0.15, 0.81], [0.165, 0.88], [0.142, 1.00], [0.160, 1.14], [0.178, 1.26], [0.165, 1.325], [0.12, 1.365], [0.055, 1.40], [0, 1.405]].map(p => new THREE.Vector2(...p)), 30); lt.applyMatrix4(T(0, 0, 0, 0, 0, 0, 1.05, 1, 0.66)); lt.computeVertexNormals();
  part(merge([[lt, jk], [new THREE.CylinderGeometry(0.045, 0.05, 0.1, 14), SKIN, T(0, 1.415, 0)], [bx(0.05, 0.20, 0.004), 0xf5f5ee, T(0, 1.27, -0.1155, -0.08)]]), 0, 0, 0);
  const leg = s => merge([[tube([[0, 0.02, 0], [s * 0.004, -0.38, -0.012], [0, -0.78, 0.006]], 0.064, 16, 12), sk], [ball(0.055), 0xf3f3f0, T(0, -0.815, -0.045, 0, 0, 0, 0.85, 0.7, 2.0)]]);
  tch.lL = part(leg(-1), -0.085, 0.86, 0); tch.lR = part(leg(1), 0.085, 0.86, 0);
  const arm = s => merge([[tube([[0, 0, 0], [s * 0.035, -0.26, 0.0], [s * 0.03, -0.50, -0.07]], 0.042, 16, 10), jk], [ball(0.052), jk], [ball(0.04), SKIN, T(s * 0.03, -0.54, -0.085, 0, 0, 0, 0.8, 1.2, 0.7)]]);
  tch.aL = part(arm(-1), -0.185, 1.315, 0); tch.aR = part(arm(1), 0.185, 1.315, 0);
  const h = part(headG.clone(), 0, 1.40, 0); h.scale.setScalar(1.06); tch.head = h; const hr = new THREE.Mesh(hairA, M(0x231813, { roughness: 0.55 })); hr.castShadow = true; h.add(hr);
  const b = new THREE.Mesh(new THREE.PlaneGeometry(0.8, 0.7), new THREE.MeshBasicMaterial({ map: blobT, transparent: true, depthWrite: false })); b.rotation.x = -PI / 2; b.position.y = 0.006; teacher.add(b); }
const W0 = { pts: [], len: 0, d: 0, on: false, seen: new Set(), pos: V3(), dir: 0 };
const reachRing = new THREE.Mesh(new THREE.RingGeometry(0.97, 1, 64), new THREE.MeshBasicMaterial({ color: 0x1b6fb0, transparent: true, opacity: 0.85, side: THREE.DoubleSide, depthWrite: false })); reachRing.rotation.x = -PI / 2; reachRing.position.y = 0.012; scene.add(reachRing);
const reachDisc = new THREE.Mesh(new THREE.CircleGeometry(1, 64), new THREE.MeshBasicMaterial({ color: 0x3c9be0, transparent: true, opacity: 0.16, depthWrite: false })); reachDisc.rotation.x = -PI / 2; reachDisc.position.y = 0.010; scene.add(reachDisc);
const pathG = new THREE.Group(); scene.add(pathG);
// 座る席の目じるしと、黒板への見通し
const mark = new THREE.Mesh(new THREE.ConeGeometry(0.11, 0.2, 24), M(0xe0442e, { emissive: 0x7a1a0c, emissiveIntensity: 0.4 })); mark.rotation.x = PI; scene.add(mark);
const fanG = new THREE.BufferGeometry(); fanG.setAttribute('position', new THREE.Float32BufferAttribute(new Float32Array(36), 3)); const fan = new THREE.Mesh(fanG, new THREE.MeshBasicMaterial({ color: 0xffd23c, transparent: true, opacity: 0.13, side: THREE.DoubleSide, depthWrite: false })); fan.frustumCulled = false; scene.add(fan);
const lSel = v.label('', [0, 0, 0], { accent: true, obj: mark });

// ---------------------------------------------------------------- 見え方の計算
const eyeOf = i => { const s = L.seats[i], k = kids[i], f = [-Math.sin(s.ry), -Math.cos(s.ry)], sc = k.h * Havg / HB, bo = bodyOff(), cx = s.x - f[0] * bo, cz = s.z - f[1] * bo, d = [-cx, -L.D / 2 - cz], l = Math.hypot(...d) || 1; return V3(cx + d[0] / l * 0.085 * sc, (NECK + eyeY) * sc, cz + d[1] / l * 0.085 * sc); };
let blk = [];                                                                                         // さえぎる物：頭と肩（だ円体）
function blockers() {
  blk = L.seats.map((s, i) => { const f = [-Math.sin(s.ry), -Math.cos(s.ry)], sc = kids[i].h * Havg / HB, x = s.x - f[0] * bodyOff(), z = s.z - f[1] * bodyOff(); return { i, e: [[x, (NECK + 0.135) * sc, z, 0.092 * sc, 0.122 * sc, 0.1 * sc], [x, 0.62 * sc, z, 0.175 * sc, 0.21 * sc, 0.15 * sc]] }; });
  if (S.mode === 'seat' && S.stand !== 'none') { const p = standAt(); blk.push({ i: -1, e: [[p.x, 1.53, p.z, 0.098, 0.13, 0.105], [p.x, 1.02, p.z, 0.2, 0.42, 0.14], [p.x, 0.45, p.z, 0.16, 0.5, 0.12]] }); }
}
const standAt = () => ({ x: S.stand === 'mid' ? 0 : S.stand === 'win' ? -1.55 : 1.55, z: -L.D / 2 + 0.52 });
const hit = (E, P, e) => { const ax = (E.x - e[0]) / e[3], ay = (E.y - e[1]) / e[4], az = (E.z - e[2]) / e[5], bx1 = (P.x - E.x) / e[3], by = (P.y - E.y) / e[4], bz = (P.z - E.z) / e[5], a = bx1 * bx1 + by * by + bz * bz, b = ax * bx1 + ay * by + az * bz, c = ax * ax + ay * ay + az * az - 1, d = b * b - a * c; if (d <= 0) return false; const t = (-b - Math.sqrt(d)) / a; return t > 0.002 && t < 0.998; };
const LEAN = 0.12, NX = 13, NY = 12, half = { up: 1, low: 1 }; let info = [];
function analyze() {
  blockers(); const zb = -L.D / 2 + 0.05; let hu = 0, hl = 0;
  info = L.seats.map((s, i) => { const E = eyeOf(i), ld = [zb - E.z, E.x], ll = Math.hypot(...ld), Es = [0, LEAN, -LEAN].map(q => ({ x: E.x + ld[0] / ll * q, y: E.y, z: E.z + ld[1] / ll * q })), near = blk.filter(b => b.i !== i && (b.i < 0 || b.e[0][2] < E.z + 0.2)).flatMap(b => b.e); let see = 0, lean = 0; for (let y = 0; y < NY; y++) { for (let x = 0; x < NX; x++) { const P = { x: -BW / 2 + BW * (x + 0.5) / NX, y: BB + BH * (y + 0.5) / NY, z: zb }; if (!near.some(e => hit(E, P, e))) { see++; lean++; if (y < NY / 2) hl++; else hu++; } else if (Es.some(q => !near.some(e => hit(q, P, e)))) lean++; } }
    const dist = Math.hypot(E.x, E.y - (BB + BH / 2), E.z - zb), ang = Math.atan2(Math.abs(E.x), E.z - zb) / DEG, far = Math.hypot(Math.abs(E.x) + BW / 2, E.z - zb), obl = Math.atan2(Math.abs(E.x) + BW / 2, E.z - zb) / DEG;
    const f = [-Math.sin(s.ry), -Math.cos(s.ry)], to = [-E.x, zb - E.z], l = Math.hypot(...to), dot = (f[0] * to[0] + f[1] * to[1]) / l, aim = Math.atan2(-to[0], -to[1]) - s.ry; const neck = Math.acos(clamp(dot, -1, 1)) / DEG; kids[i].turn = Math.atan2(Math.sin(aim), Math.cos(aim)) * 0.8; kids[i].pit = Math.atan2(BB + BH / 2 - E.y, l) * 0.8;
    return { E, dist, ang, obl, far, see: see / (NX * NY), lean: lean / (NX * NY), neck }; });
  const tot = L.seats.length * NX * NY / 2; half.up = hu / tot; half.low = hl / tot;
}
// 読めるかどうか：産総研の式 P＝8.6×(距離÷視力)＋4.1 ポイント（ゴシック体・漢字11〜15画）。1ポイント＝0.3528mm
const minMM = (d, vis) => 0.3528 * (8.6 * d / vis + 4.1), ratio = d => S.size * 10 / minMM(d, S.vis);
const READ = [[0.9, '非常に読みづらい', '#c8432f'], [1.2, '読みづらい', '#ef9a4a'], [1.7, '普通に読める', '#f2d98a'], [2.2, '読みやすい', '#86c2d8'], [1e9, '非常に読みやすい', '#3b86b8']], readOf = r => READ.find(q => r < q[0]);
const SEE = [[0.5, '#c8432f'], [0.7, '#ef9a4a'], [0.85, '#f2d98a'], [0.95, '#86c2d8'], [9, '#3b86b8']];

// ---------------------------------------------------------------- 目線カメラ
const fp = { on: false, k: 0, who: 'kid', pos: V3(), look: V3(), th0: 0, ph0: 0, d0: 1 }, oP = V3(), oQ = new THREE.Quaternion(), fQ = new THREE.Quaternion(), lm = new THREE.Matrix4();
function setFP(on, who = 'kid') { if (on && !fp.on) { fp.th0 = v.goal.th; fp.ph0 = v.goal.ph; fp.d0 = v.goal.dist; } if (!on && fp.on) { v.goal.th = fp.th0; v.goal.ph = fp.ph0; v.goal.dist = fp.d0; } fp.on = on; fp.who = who; document.querySelectorAll('#camRow button').forEach(b => b.classList.toggle('dim', on)); }
v.onFrame((t, dt) => {
  if (!L) return; dt = Math.min(dt, 0.1);
  if (W0.on) walkStep(dt);
  place(t); const S0 = S.mode === 'seat', sk = kids[S.sel], e = info[S.sel] && info[S.sel].E;
  mark.visible = S0 && fp.k < 0.4; mark.position.set(e ? e.x : 0, 0.79 * Havg * 1.05 + 0.24 + Math.sin(t * 2.6) * 0.03, e ? e.z : 0); lSel.show = mark.visible; fan.visible = S0 && fp.k < 0.3 && !A.busy;
  fp.k = clamp(fp.k + (fp.on ? 1 : -1) * dt / 1.1); const k = ease.io(fp.k); ceilG.visible = camera.position.y < 2.95 || k > 0.7;
  if (k > 0.001) {
    if (fp.who === 'kid' && e) { fp.pos.lerp(e, fp.k < 0.05 ? 1 : 1 - Math.pow(0.001, dt)); fp.look.set(e.x * 0.35, BB + BH * 0.5, -L.D / 2); }
    else if (fp.who === 'teacher') { const p = teacher.position, h = W0.dir; fp.pos.lerp(_p.set(p.x, 1.5, p.z), fp.k < 0.05 ? 1 : 1 - Math.pow(0.0001, dt)); _s.set(p.x - Math.sin(h) * 2.2, 0.55, p.z - Math.cos(h) * 2.2); fp.look.lerp(_s, fp.k < 0.05 ? 1 : 1 - Math.pow(0.02, dt)); }
    oP.copy(camera.position); oQ.copy(camera.quaternion); lm.lookAt(fp.pos, fp.look, UPY); fQ.setFromRotationMatrix(lm); _e.setFromQuaternion(fQ, 'YXZ'); _e.y += (v.cam.th - fp.th0) * 0.7; _e.x = clamp(_e.x - (v.cam.ph - fp.ph0) * 0.7, -1.4, 1.2); fQ.setFromEuler(_e);
    camera.position.lerpVectors(oP, fp.pos, k); camera.quaternion.copy(oQ).slerp(fQ, k); const nar = camera.aspect < 1.35 ? 1.12 : 1; camera.fov = lerp(35, clamp(54 * nar * Math.pow(v.cam.dist / fp.d0, 0.8), 14, 78), k);
  } else camera.fov = 35;
  camera.updateProjectionMatrix();
});

// ---------------------------------------------------------------- 歩いて回る
const ROUTE = { all: ['すべての通路（S字）'], ring: ['外がわを1周'], mid: ['まん中を往復'], stay: ['前に立ったまま'] }, WALK = 0.6;       // 歩く速さ 0.6m/s（例）
function makeRoute() {
  const a = L.aisles, zf = L.zf, zb = L.zb, P = [], u = L.kind === 'u', X = a.length - 1, half = a.slice().sort((p, q) => Math.abs(p) - Math.abs(q))[0];
  if (S.route === 'stay') P.push([0, zf]);
  else if (S.route === 'mid') P.push([0, zf], [half, zf], [half, zb], [half, zf], [0, zf]);
  else if (S.route === 'ring' || u) P.push([0, zf], [a[0], zf], [a[0], zb], [a[X], zb], [a[X], zf], [0, zf]);
  else { P.push([0, zf]); a.forEach((x, i) => i % 2 ? P.push([x, zb], [x, zf]) : P.push([x, zf], [x, zb])); if (a.length % 2) P.push([a[X], zf]); P.push([0, zf]); }
  const pts = P.filter((p, i) => !i || Math.hypot(p[0] - P[i - 1][0], p[1] - P[i - 1][1]) > 0.02); W0.pts = pts; W0.len = pts.reduce((s, p, i) => i ? s + Math.hypot(p[0] - pts[i - 1][0], p[1] - pts[i - 1][1]) : 0, 0);
  W0.d = 0; W0.on = false; W0.seen = new Set(); pathG.clear();
  for (let i = 1; i < pts.length; i++) { const [x0, z0] = pts[i - 1], [x1, z1] = pts[i], l = Math.hypot(x1 - x0, z1 - z0), n = Math.max(1, Math.round(l / 0.32)); for (let k = 0; k < n; k++) { const q = (k + 0.5) / n, m = new THREE.Mesh(ARW, ARM); m.position.set(lerp(x0, x1, q), 0.014, lerp(z0, z1, q)); m.rotation.y = Math.atan2(-(x1 - x0), -(z1 - z0)); pathG.add(m); } }
  $('playBtn').textContent = '🚶 歩いて回る'; setTeacher(0); look();
}
const ARW = new THREE.ShapeGeometry(new THREE.Shape([[0, 0.09], [0.07, -0.05], [0, -0.015], [-0.07, -0.05]].map(p => new THREE.Vector2(...p)))); ARW.rotateX(-PI / 2); const ARM = new THREE.MeshBasicMaterial({ color: 0xe0442e, side: THREE.DoubleSide });
function setTeacher(d) { const p = W0.pts; if (!p.length) return; let r = d, i = 1; while (i < p.length) { const l = Math.hypot(p[i][0] - p[i - 1][0], p[i][1] - p[i - 1][1]); if (r <= l || i === p.length - 1) { const q = clamp(r / l), dx = p[i][0] - p[i - 1][0], dz = p[i][1] - p[i - 1][1]; teacher.position.set(p[i - 1][0] + dx * q, 0, p[i - 1][1] + dz * q); W0.dir = Math.atan2(-dx, -dz); break; } r -= l; i++; } if (p.length === 1) { teacher.position.set(p[0][0], 0, p[0][1]); W0.dir = PI; } }
function look() { // いま手元が見える子：机まで reach 以内で、間に頭や肩がない
  const E = { x: teacher.position.x, y: 1.5, z: teacher.position.z }, dh = deskH(), now = new Set(); L.seats.forEach((s, i) => { if (Math.hypot(s.x - E.x, s.z - E.z) <= S.reach && !blk.some(b => b.e.some(e => hit(E, { x: s.x, y: dh, z: s.z }, e)))) { now.add(i); W0.seen.add(i); } }); W0.now = now; return now; }
function walkStep(dt) {
  W0.d += dt * 2.3; const end = W0.d >= W0.len; setTeacher(Math.min(W0.d, W0.len)); look();
  const w = W0.d * 5.2, a = Math.sin(w) * 0.5; tch.lL.rotation.x = a; tch.lR.rotation.x = -a; tch.aL.rotation.x = -a * 0.7; tch.aR.rotation.x = a * 0.7; teacher.position.y = Math.abs(Math.cos(w)) * 0.012;
  if (end) { W0.on = false; for (const k of ['lL', 'lR', 'aL', 'aR']) tch[k].rotation.x = 0; $('playBtn').textContent = '🚶 もう一度歩く'; }
  paint(); result();
}
let turnTo = 0; v.onFrame((t, dt) => { if (S.mode === 'walk') { let d = W0.dir - teacher.rotation.y; d = Math.atan2(Math.sin(d), Math.cos(d)); teacher.rotation.y += d * (1 - Math.pow(0.0005, dt)); tch.head.rotation.set(-0.28, Math.sin(t * 1.4) * 0.5 * (W0.on ? 1 : 0.3), 0); } });

// ---------------------------------------------------------------- 色をぬる・結果を出す
function paint() {
  kids.forEach((k, i) => { let c = WOODC; if (i < L.seats.length) { if (S.mode === 'seat' && S.paint === 'read') c = readOf(ratio(info[i].dist))[2]; else if (S.mode === 'seat' && S.paint === 'see') c = SEE.find(q => info[i].see < q[0])[1]; else if (S.mode === 'walk') c = W0.now && W0.now.has(i) ? '#ffd23c' : W0.seen.has(i) ? '#4b93c4' : '#f4f1ea'; else if (S.mode === 'layout') c = info[i].neck > 75 ? '#c8432f' : info[i].neck > 45 ? '#ef9a4a' : WOODC; } topGoal[i].set(c); });
}
const stat = (i, k, val) => { const e = $(['s1', 's2', 's3'][i]); e.textContent = val; e.previousElementSibling.textContent = k; };
const mmss = s => s < 60 ? Math.round(s) + '秒' : Math.floor(s / 60) + '分' + (Math.round(s % 60) ? Math.round(s % 60) + '秒' : '');
const seatName = i => { const s = L.seats[i]; if (s.row) return '前から' + s.row + '番目・窓側から' + s.col + '列目の席'; if (s.g) return s.g + '班の席'; return s.ry ? (s.x < 0 ? '窓側の列の席' : '廊下側の列の席') : '後ろの列の席'; };
// 黒板の地の色と文字の色の、明るさの差（コントラスト比。WCAG 2 の計算式）。色の見え方は Machado ほか 2009 の行列
const CVM = { p: [[0.152286, 1.052583, -0.204868], [0.114503, 0.786281, 0.099216], [-0.003882, -0.048116, 1.051998]], d: [[0.367322, 0.860646, -0.227968], [0.280085, 0.672501, 0.047413], [-0.01182, 0.04294, 0.968881]] };
const lumi = (hex, t) => { let c = [1, 3, 5].map(i => parseInt(hex.substr(i, 2), 16) / 255).map(u => u <= 0.04045 ? u / 12.92 : ((u + 0.055) / 1.055) ** 2.4); if (CVM[t]) c = CVM[t].map(m => clamp(m[0] * c[0] + m[1] * c[1] + m[2] * c[2])); return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]; };
const contrast = (k, t = S.cvd) => { const a = lumi(CH[k][1], t), b = lumi(BG, t); return (Math.max(a, b) + 0.05) / (Math.min(a, b) + 0.05); };
function result() {
  const n = L.seats.length; let big, unit = '', lab, sub, note, share;
  if (S.mode === 'seat') {
    const q = info[S.sel], r = ratio(q.dist), bad = info.filter(p => ratio(p.dist) < 1.2).length, mx = Math.max(...info.map(p => p.dist)), need = d => Math.ceil(minMM(d, S.vis) * 1.2 / 10);
    lab = seatName(S.sel) + 'から見た' + S.size + 'cmの文字は'; big = readOf(r)[1]; sub = '黒板のまん中まで ' + q.dist.toFixed(1) + 'm・視力 ' + S.vis.toFixed(1) + ' のめやす';
    const cr = contrast(S.chalk), dim = cr < 4.5;
    if (dim) { lab = { red: '赤い', blue: '青い', green: '緑の' }[S.chalk] + 'チョークの文字と、黒板の色との明るさの差は'; big = cr.toFixed(1) + '倍（見えにくい）'; sub = '白は' + contrast('white').toFixed(1) + '倍、黄は' + contrast('yellow').toFixed(1) + '倍。4.5倍より小さいと読みにくい（Webの文字の基準を当てはめためやす）'; }
    stat(0, 'じっとしたまま見える黒板の広さ', Math.round(q.see * 100) + '%'); stat(1, '黒板を見る角度（ななめの度合い）', Math.round(q.ang) + '°'); stat(2, '教室全体で「読みづらい」席', bad + ' / ' + n + '席');
    const av = f => info.reduce((a, p) => a + p[f], 0) / n, hid = q => Math.round((1 - q) * 100), low = '黒板の<b>下半分</b>は、前の人の頭や肩で、1席あたり平均<b>' + hid(half.low) + '%</b>がかくれます（上半分は' + hid(half.up) + '%）。大事なことは上のほうに書き、下のほうに書いたら少し待つと、見落としがへります。';
    note = '<strong>' + low + '</strong><br>体を左右に12cmほどずらしてよければ、平均で' + Math.round(av('lean') * 100) + '%が見えます。「見えにくいときは、体をずらしていいよ」のひとことも役に立ちます。<br>いちばん後ろの席（' + mx.toFixed(1) + 'm）で、視力' + S.vis.toFixed(1) + 'の子に「普通に読める」大きさにするには、<b>約' + need(mx) + 'cm</b>以上の文字がいります。' + S.size + 'cmの文字なら、黒板1面に 横' + S.cap[0] + '字・たて' + S.cap[1] + '行くらい書けます。' + (S.chalk === 'white' || S.chalk === 'yellow' ? '' : '<br><b>' + CH[S.chalk][0] + 'のチョーク</b>は、黒板の地の色との明るさの差が小さく、見えにくい色です。「色の見え方」をP型・D型に切りかえて確かめてください。') + '<br><span style="font-size:12.5px">※ 読みやすさは、印刷した文字（白地に黒）の実験式から計算しためやすです。手書きのチョークの文字は、これより読みにくいことがあります。</span>';
    share = '後ろの席（' + mx.toFixed(1) + 'm）で視力' + S.vis.toFixed(1) + 'の子が普通に読める板書の文字は、約' + need(mx) + 'cm以上✏️';
  } else if (S.mode === 'walk') {
    const done = !W0.on && W0.d >= W0.len && W0.len > 0, seen = W0.seen.size, tw = W0.len / WALK, tot = tw + n * S.sec, stay = S.route === 'stay';
    lab = stay ? '前に立ったままで、手元が見えるのは' : done ? 'この回り方で、手元を見られたのは' : W0.on ? 'ここまでに、手元を見られたのは' : '「歩いて回る」をおすと、数えます'; big = seen + ' / ' + n; unit = '人'; sub = stay ? '机まで' + S.reach.toFixed(1) + 'm以内で、間に人がいない席だけを数えています' : done ? (seen === n ? '全員の手元を見られました' : 'あと' + (n - seen) + '人の手元が見えていません（白い机）') : '黄色＝いま見えている机、青＝もう見た机、白＝まだの机';
    stat(0, '歩く道のり', stay ? '0 m' : W0.len.toFixed(0) + ' m'); stat(1, '歩くだけの時間', stay ? '—' : '約' + mmss(tw)); stat(2, '1人に' + S.sec + '秒ずつ声をかけると', stay ? '—' : '約' + mmss(tot));
    note = '<strong>' + n + '人に' + S.sec + '秒ずつ声をかけながら回ると、約' + mmss(n * S.sec + (stay ? 0 : tw)) + '。</strong>45分の授業の' + Math.round((n * S.sec + (stay ? 0 : tw)) / 27) + '%にあたります。1回で全員に声をかけるのがむずかしいときは、「1周目は全員の手元を見るだけ」「2周目に、気になった子へ声をかける」のように、回る目的を分けて考えられます。<br>通路のいちばんせまい所は約' + Math.round(L.aisle * 100) + 'cmです。' + (L.aisle < 0.45 ? '<b>荷物が出ていると、通りにくい幅です。</b>' : '') + '<br><span style="font-size:12.5px">※ 歩く速さは秒速' + WALK + 'm、「手元が見える」は机のまん中まで' + S.reach.toFixed(1) + 'm以内で間に頭や肩がないこととした、この教材での決め（例）です。画面では速く動かしています。</span>';
    share = n + '人の教室を机間指導。1人' + S.sec + '秒ずつ声をかけると、約' + mmss(tot) + 'かかる🚶';
  } else {
    const per = L.W * L.D / n, mx = Math.max(...info.map(p => p.dist)), nk = info.filter(p => p.neck > 45).length, a = L.aisle * 100;
    lab = LAY[S.lay][0] + '（' + L.name + '）で、' + (S.lay === 'u' ? 'まん中の空きは' : '通路のいちばんせまい所は'); big = S.lay === 'u' ? L.aisle.toFixed(1) : Math.round(a); unit = S.lay === 'u' ? 'm' : 'cm'; sub = L.short ? 'この広さでは、あと' + L.short + '人分の机が入りません' : S.lay === 'u' ? 'まん中に、発表や先生が動くための広い場所ができます' : a >= 50 ? '肩幅（約46cm）より広く、人が通れる幅です' : a >= 40 ? 'かばんや荷物が出ていると、通りにくい幅です' : 'かなりせまく、横向きでないと通りにくい幅です';
    stat(0, '1人あたりの教室の広さ', per.toFixed(1) + '㎡'); stat(1, 'いちばん遠い席から黒板まで', mx.toFixed(1) + 'm'); stat(2, '黒板を見るのに45°より大きく首を回す席', nk + ' / ' + n + '席');
    const t = { single: '<strong>全員が黒板を正面に見られて、机の間を歩きやすい形です。</strong>その代わり、奥行きが深くなり、後ろの席は黒板から遠くなります。', pair: '<strong>となりと相談しやすく、段の数がへるので、後ろの席が黒板に近くなります。</strong>1人ずつの形とくらべて、「いちばん遠い席」の数字を見てください。', group: '<strong>話し合いや作業に向いた形です。</strong>体が横を向くので、黒板を見るには大きく首を回します（オレンジ・赤の机）。長く説明する時間は、いすの向きを変えさせるか、前を向く形にもどします。', u: '<strong>おたがいの顔が見えるので、全体での話し合いに向いた形です。</strong>前のはしの席は、黒板をかなりななめから見ることになります。板書は中央に、大きめに書きます。' };
    note = t[S.lay] + '<br>' + (S.n > 35 ? '' : '人数を40人に変えると、同じ教室で通路がどれだけせまくなるかをくらべられます。') + '<br><span style="font-size:12.5px">※ 通路50cmは、武蔵野市が教室の広さを検討したときの想定（成人男性の平均肩幅460mmを考えて500mm）を参考にしています。机の後ろの空きは50cmを基本に、入りきらないときはつめています。</span>';
    share = S.n + '人の教室を「' + LAY[S.lay][0] + '」にすると、1人あたり' + per.toFixed(1) + '㎡、いちばん後ろは黒板から' + mx.toFixed(1) + 'm🪑';
  }
  $('resLabel').textContent = lab; if ($('big').textContent !== String(big)) $('big').textContent = big; $('bigUnit').textContent = unit; $('sub').textContent = sub; $('resNote').innerHTML = note; window.SHARE = share + '\n教室を3Dで確かめる👇';
  inset();
}
// 小窓：その席から見た文字（視力に合わせてぼかす。めやす）
const insC = $('insCv');
function inset() {
  const lg = a => a.map(r => '<span><i style="background:' + r[0] + '"></i>' + r[1] + '</span>').join('');
  const on = S.mode === 'seat'; $('ins').style.display = on ? '' : 'none'; $('legend').innerHTML = S.mode === 'seat' && S.paint === 'read' ? lg(READ.map(r => [r[2], r[1]])) : S.mode === 'seat' && S.paint === 'see' ? lg([['#c8432f', '半分も見えない'], ['#ef9a4a', '〜7割'], ['#f2d98a', '〜85%'], ['#86c2d8', '〜95%'], ['#3b86b8', 'ほぼ全部見える']]) : S.mode === 'walk' ? lg([['#ffd23c', 'いま見えている'], ['#4b93c4', 'もう見た'], ['#f4f1ea', 'まだ見ていない']]) : S.mode === 'layout' ? lg([['#ef9a4a', '黒板を見るのに45°より大きく首を回す'], ['#c8432f', '75°より大きい']]) : '';
  if (!on || !sampleAt) return; const g = insC.getContext('2d'), cm = boardCv.width / 360, wcm = 62, sw = wcm * cm, sh = sw * insC.height / insC.width, [x, y, , px] = sampleAt, q = info[S.sel]; g.fillStyle = BG; g.fillRect(0, 0, insC.width, insC.height); g.drawImage(boardCv, x - 3 * cm, y - px * 0.36 - sh / 2, sw, sh, 0, 0, insC.width, insC.height);
  const mar = q.dist * 100 * Math.tan(1 / 60 * DEG) / S.vis; insC.style.filter = `blur(${(0.55 * mar * (insC.clientWidth || 190) / wcm).toFixed(2)}px)`; $('insT').textContent = '視力' + S.vis.toFixed(1) + 'で ' + q.dist.toFixed(1) + 'm先の文字（めやす）';
}

// ---------------------------------------------------------------- 動かす
function relayout(animate = true) {
  L = layout(S.lay, S.n); Havg = GRADE[S.grade][1]; const n = L.seats.length; S.sel = clamp(S.sel, 0, n - 1); analyze(); dirty = false; refresh.key = S.mode + S.stand; A.stop();
  kids.forEach((k, i) => { const g = L.seats[i], a = { x: k.x, z: k.z, ry: k.ry, k: k.k }, b = g ? { x: g.x, z: g.z, ry: g.ry, k: 1 } : { x: k.x, z: k.z, ry: k.ry, k: 0 }; if (!a.k && g) { a.x = g.x; a.z = g.z; a.ry = g.ry; } let dr = Math.atan2(Math.sin(b.ry - a.ry), Math.cos(b.ry - a.ry)); const f = q => { k.x = lerp(a.x, b.x, q); k.z = lerp(a.z, b.z, q); k.ry = q >= 1 ? b.ry : a.ry + dr * q; k.k = lerp(a.k, b.k, q); }; if (animate) A.run(0.9, f, { delay: i * 0.012 }); else f(1); });
  makeRoute(); refresh();
}
let dirty = true; function refresh() {
  const key = S.mode + S.stand; if (dirty || key !== refresh.key) { analyze(); refresh.key = key; dirty = false; } drawBoard(); paint();
  const W1 = S.mode === 'walk'; tShow = W1 || (S.mode === 'seat' && S.stand !== 'none'); reachRing.visible = reachDisc.visible = W1; pathG.visible = W1 && S.route !== 'stay'; reachRing.scale.setScalar(S.reach); reachDisc.scale.setScalar(S.reach);
  if (S.mode === 'seat' && S.stand !== 'none') { const p = standAt(); teacher.position.set(p.x, 0, p.z); teacher.rotation.y = 0; tch.aR.rotation.set(2.45, 0, 0.12); tch.head.rotation.set(0.12, 0, 0); } else if (!W0.on) { tch.aR.rotation.set(0, 0, 0); if (W1) { setTeacher(Math.min(W0.d, W0.len)); look(); paint(); } }
  const q = info[S.sel]; lSel.set('この席 ' + q.dist.toFixed(1) + 'm'); { const E = q.E, z = -L.D / 2 + 0.05, a = [[-BW / 2, BB], [BW / 2, BB], [BW / 2, BB + BH], [-BW / 2, BB + BH]], p = fanG.attributes.position; let i = 0; for (let k = 0; k < 4; k++) { const [x0, y0] = a[k], [x1, y1] = a[(k + 1) % 4]; p.setXYZ(i++, E.x, E.y, E.z); p.setXYZ(i++, x0, y0, z); p.setXYZ(i++, x1, y1, z); } p.needsUpdate = true; }
  $('sizeL').textContent = S.size + ' cm'; $('visL').textContent = S.vis.toFixed(1); $('reachL').textContent = S.reach.toFixed(1) + ' m'; $('secL').textContent = S.sec + ' 秒'; result();
}
let tShow = false; v.onFrame(() => { teacher.visible = tShow && !(fp.who === 'teacher' && fp.k > 0.45); reachRing.position.x = reachDisc.position.x = teacher.position.x; reachRing.position.z = reachDisc.position.z = teacher.position.z; });
const pick = (id, obj, key, fn) => { const e = $(id); if (!e) return; const names = Object.entries(obj); e.innerHTML = names.map(([k, o]) => '<button type="button" data-k="' + k + '"' + (String(S[key]) === k ? ' class="on"' : '') + '>' + ((Array.isArray(o) ? o[0] : o) || o) + '</button>').join(''); e.addEventListener('click', ev => { const b = ev.target.closest('button'); if (!b) return; S[key] = key === 'n' ? +b.dataset.k : b.dataset.k; e.querySelectorAll('button').forEach(x => x.classList.toggle('on', x === b)); fn(S[key]); }); };
const sitText = () => { $('sitBtn').textContent = S.sit ? '👀 教室全体にもどる' : '🪑 この席に座って黒板を見る'; };
function setMode(m) {
  S.mode = m; $('mode').querySelectorAll('button').forEach(b => b.classList.toggle('on', b.dataset.k === m)); for (const [k, id] of [['seat', 'mSeat'], ['walk', 'mWalk'], ['layout', 'mLay']]) $(id).style.display = k === m ? '' : 'none';
  if (S.sit) { S.sit = false; sitText(); } setFP(m === 'walk' && S.eye === 'eye', 'teacher'); if (m === 'walk') makeRoute(); else W0.on = false; refresh();
}
const MODES = { seat: '🪑 席に座る', walk: '🚶 歩いて回る', layout: '🔁 ならべかえる' };
$('mode').innerHTML = Object.entries(MODES).map(([k, t]) => '<button type="button" data-k="' + k + '">' + t + '</button>').join(''); $('mode').addEventListener('click', e => { const b = e.target.closest('button'); if (b) setMode(b.dataset.k); });
if (LAY[Q.get('lay')]) S.lay = Q.get('lay'); if ([25, 30, 35, 40].includes(+Q.get('n'))) S.n = +Q.get('n'); if (GRADE[Q.get('grade')]) S.grade = Q.get('grade'); if (CH[Q.get('chalk')]) S.chalk = Q.get('chalk'); if (ROUTE[Q.get('route')]) S.route = Q.get('route');
pick('lay', LAY, 'lay', () => relayout()); pick('num', { 25: '25人', 30: '30人', 35: '35人', 40: '40人' }, 'n', () => relayout()); pick('room', ROOM, 'room', () => { buildRoom(); relayout(); }); pick('grade', GRADE, 'grade', () => relayout()); pick('desk', DESK, 'desk', () => relayout());
pick('chalk', CH, 'chalk', refresh); pick('stand', { none: 'いない', win: '窓側', mid: 'まん中', cor: '廊下側' }, 'stand', refresh); pick('paint', { read: '文字の読みやすさ', see: '黒板の見える広さ', off: 'ぬらない' }, 'paint', refresh);
pick('cvd', { c: '多くの人（C型）', p: 'P型（1型）', d: 'D型（2型）' }, 'cvd', k => { renderer.domElement.style.filter = k === 'c' ? '' : 'url(#cvd-' + k + ')'; $('insW').style.filter = k === 'c' ? '' : 'url(#cvd-' + k + ')'; });
pick('route', ROUTE, 'route', () => { makeRoute(); refresh(); }); pick('eye', { all: '教室全体', eye: '先生の目線' }, 'eye', k => setFP(k === 'eye', 'teacher'));
$('spot').addEventListener('click', e => { const b = e.target.closest('button'); if (!b) return; const w = b.dataset.k, sc = s => w === 'bw' ? s.z * 2 - s.x : w === 'bc' ? s.z * 2 + s.x : w === 'mid' ? -Math.hypot(s.x, s.z - 0.4) : w === 'fw' ? -s.z * 2 - s.x : -s.z * 2 + s.x; S.sel = L.seats.map((s, i) => [sc(s), i]).sort((a, c) => c[0] - a[0])[0][1]; refresh(); });
$('sitBtn').onclick = () => { S.sit = !S.sit; setFP(S.sit, 'kid'); sitText(); };
$('playBtn').onclick = () => { if (S.route === 'stay') { refresh(); return; } if (W0.on) { W0.on = false; $('playBtn').textContent = '▶ つづきを歩く'; result(); return; } if (W0.d >= W0.len) { W0.d = 0; W0.seen = new Set(); } W0.on = true; $('playBtn').textContent = '❚❚ 止まる'; };
$('size').addEventListener('input', e => { S.size = +e.target.value; refresh(); }); $('vis').addEventListener('input', e => { S.vis = +e.target.value; refresh(); }); $('reach').addEventListener('input', e => { S.reach = +e.target.value; W0.seen = new Set(); refresh(); }); $('sec').addEventListener('input', e => { S.sec = +e.target.value; refresh(); });
document.querySelectorAll('#camRow button').forEach(b => b.addEventListener('click', () => { if (fp.on) { S.sit = false; sitText(); if (S.eye === 'eye') { S.eye = 'all'; $('eye').querySelectorAll('button').forEach(x => x.classList.toggle('on', x.dataset.k === 'all')); } const g = { th: v.goal.th, ph: v.goal.ph, d: v.goal.dist }; setFP(false); v.goal.th = g.th; v.goal.ph = g.ph; v.goal.dist = g.d; } }));
{ // 机をタップして席をえらぶ（動かしたときは回転）
  const rc = new THREE.Raycaster(), m = new THREE.Vector2(); let dn = null; const el = $('view');
  el.addEventListener('pointerdown', e => { dn = [e.clientX, e.clientY]; });
  el.addEventListener('pointerup', e => { if (!dn || Math.hypot(e.clientX - dn[0], e.clientY - dn[1]) > 6 || e.target.closest('button') || S.mode !== 'seat') return; const r = el.getBoundingClientRect(); m.set((e.clientX - r.left) / r.width * 2 - 1, 1 - (e.clientY - r.top) / r.height * 2); rc.setFromCamera(m, camera); let best = null; for (const k of ['top', 'shirt', 'head', 'hairA', 'hairB', 'chair']) { I[k].boundingSphere = null; for (const h of rc.intersectObject(I[k])) if (h.instanceId < L.seats.length && (!best || h.distance < best.distance)) best = h; } if (best) { S.sel = best.instanceId; refresh(); } });
}
sitText(); buildRoom(); S.sel = 0; relayout(false); { const m = Q.get('mode'); setMode(MODES[m] ? m : 'seat'); } $('spot').querySelector('[data-k=bc]').click();
if (Q.get('sit') === '1') $('sitBtn').click();
window.__kyou = { S, W0, get L() { return L; }, get info() { return info; }, half, relayout, refresh };
