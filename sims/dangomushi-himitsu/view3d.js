// ダンゴムシのひみつ 主役の3D（1＝1cm）
// ①迷路：曲がる向きは、直前に曲がった向きと「道の長さ」で決まる割合 D.p(長さ, 歩き方) で選ぶ（割合の出どころは index.html の __dg と参考資料）
// ②丸まり：mushi.js の update({k})  ③好きな場所：place.js の決まりごと
import { THREE, createView } from '../../assets/three/sim3d.js';
import { ease } from '../../assets/three/anim3d.js';
import { makeMushi, crowd, SEGS, R, HEADX } from './mushi.js';
import { PlaceSim } from './place.js';
const D = window.__dg, el = document.getElementById('view3d'), REDUCE = matchMedia('(prefers-reduced-motion:reduce)').matches;
const TAU = Math.PI * 2, clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x)), lerp = (a, b, k) => a + (b - a) * k, wrapA = a => { a = (a + Math.PI) % TAU; if (a < 0) a += TAU; return a - Math.PI; };
let seedN = 11; const rs = () => (seedN = (seedN * 16807) % 2147483647) / 2147483647;
const FOG = 0xcdd6b4;
const v = createView(el, { views: { a: { tgt: [-4, .3, 0], dist: 2.1, th: 1.05, ph: .1 } }, bg: FOG, fov: 38, near: .04, far: 260, minDist: .9, maxDist: 70 });
const { scene, renderer, sun, hemi, cam, goal, camera } = v, SM = v.mobile;
renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = 1.18; scene.fog = new THREE.Fog(FOG, 9, 26);
hemi.color.setHex(0xfdf6e0); hemi.groundColor.setHex(0x6d6a48); hemi.intensity = 1.25; sun.color.setHex(0xffeccb); sun.intensity = 2.7; sun.shadow.bias = -.0006; sun.shadow.normalBias = .012; sun.shadow.radius = 3;
const mat = (color, o = {}) => new THREE.MeshStandardMaterial({ color, roughness: .85, metalness: 0, ...o });

/* ---------- 部品をまとめる ---------- */
const m4 = new THREE.Matrix4(), Q = new THREE.Quaternion(), E = new THREE.Euler(), V1 = new THREE.Vector3(), V2 = new THREE.Vector3(), V3 = new THREE.Vector3(), Y = new THREE.Vector3(0, 1, 0), tc = new THREE.Color();
const T = (x = 0, y = 0, z = 0, rx = 0, ry = 0, rz = 0, sx = 1, sy = sx, sz = sx) => new THREE.Matrix4().compose(new THREE.Vector3(x, y, z), new THREE.Quaternion().setFromEuler(new THREE.Euler(rx, ry, rz)), new THREE.Vector3(sx, sy, sz));
function merge(list) { const P = [], N = [], C = []; for (const [g0, m, c] of list) { const g = g0.index ? g0.toNonIndexed() : g0.clone(); g.applyMatrix4(m); const p = g.attributes.position, n = g.attributes.normal; for (let i = 0; i < p.count; i++) { P.push(p.getX(i), p.getY(i), p.getZ(i)); N.push(n.getX(i), n.getY(i), n.getZ(i)); typeof c === 'function' ? c(p.getX(i), p.getY(i), p.getZ(i)) : tc.setHex(c); C.push(tc.r, tc.g, tc.b); } } const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(N, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(C, 3)); return g; }
const cvs = (w, h, f) => { const c = document.createElement('canvas'); c.width = w; c.height = h; f(c.getContext('2d'), w, h); return c; }, texOf = (c, srgb = true) => { const t = new THREE.CanvasTexture(c); if (srgb) t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = 4; return t; };

/* ---------- 空と、映りこみ ---------- */
const skyC = cvs(1024, 512, (g, w, h) => { const l = g.createLinearGradient(0, 0, 0, h); l.addColorStop(0, '#4f7446'); l.addColorStop(.28, '#86a05f'); l.addColorStop(.44, '#c3cf97'); l.addColorStop(.5, '#dfe3bf'); l.addColorStop(.56, '#cdd6b4'); l.addColorStop(1, '#6b6a45'); g.fillStyle = l; g.fillRect(0, 0, w, h);
  for (let i = 0; i < 26; i++) { const x = rs() * w, ww = 10 + rs() * 34; g.fillStyle = `rgba(${70 + rs() * 40},${72 + rs() * 30},44,${.10 + rs() * .16})`; g.fillRect(x, 0, ww, h * .53); }
  for (let i = 0; i < 210; i++) { const x = rs() * w, y = Math.pow(rs(), .8) * h * .5, r = 6 + rs() * 30, a = .05 + rs() * .16, q = g.createRadialGradient(x, y, r * .6, x, y, r), c = rs() < .55 ? '255,250,205' : rs() < .5 ? '190,214,120' : '96,132,70'; q.addColorStop(0, `rgba(${c},${a})`); q.addColorStop(.85, `rgba(${c},${a * 1.1})`); q.addColorStop(1, `rgba(${c},0)`); g.fillStyle = q; g.beginPath(); g.arc(x, y, r, 0, 7); g.fill(); } });
const skyT = new THREE.CanvasTexture(skyC); skyT.colorSpace = THREE.SRGBColorSpace; skyT.mapping = THREE.EquirectangularReflectionMapping;
const dome = new THREE.Mesh(new THREE.SphereGeometry(120, 40, 20), new THREE.MeshBasicMaterial({ map: skyT, side: THREE.BackSide, fog: false, toneMapped: false, depthWrite: false })); dome.renderOrder = -1; scene.add(dome);
let ENV = null; { const pm = new THREE.PMREMGenerator(renderer), s = new THREE.Scene(); s.add(new THREE.Mesh(new THREE.SphereGeometry(20, 32, 16), new THREE.MeshBasicMaterial({ map: skyT, side: THREE.BackSide }))); const lamp = new THREE.Mesh(new THREE.PlaneGeometry(9, 5), new THREE.MeshBasicMaterial({ color: new THREE.Color(9, 8.6, 7.4), side: THREE.DoubleSide })); lamp.position.set(-7, 12, 7); lamp.lookAt(0, 0, 0); s.add(lamp); const l2 = lamp.clone(); l2.material = new THREE.MeshBasicMaterial({ color: new THREE.Color(2.4, 2.9, 3.2), side: THREE.DoubleSide }); l2.position.set(10, 7, -8); l2.lookAt(0, 0, 0); s.add(l2); ENV = pm.fromScene(s, .03, .1, 60).texture; pm.dispose(); }

/* ---------- 森の地面 ---------- */
const soilC = cvs(1024, 1024, (g, w) => { g.fillStyle = '#64513b'; g.fillRect(0, 0, w, w); const dot = (n, f) => { for (let i = 0; i < n; i++) { const x = rs() * w, y = rs() * w, r = f(g); for (const dx of [-w, 0, w]) for (const dy of [-w, 0, w]) if (x + dx > -80 && x + dx < w + 80 && y + dy > -80 && y + dy < w + 80) { g.beginPath(); g.ellipse(x + dx, y + dy, r, r * (.5 + (i % 5) * .12), i, 0, 7); g.fill(); } } };
  dot(170, q => { q.fillStyle = `rgba(${rs() < .5 ? '58,44,30' : '128,106,74'},.13)`; return 26 + rs() * 60; }); dot(60, q => { q.fillStyle = 'rgba(92,112,52,.17)'; return 22 + rs() * 50; }); dot(3600, q => { q.fillStyle = `rgba(${['40,30,20', '150,126,92', '96,78,54', '186,164,126', '70,56,38'][Math.floor(rs() * 5)]},${.35 + rs() * .5})`; return 1 + rs() * 4.4; });
  for (let i = 0; i < 260; i++) { g.strokeStyle = `rgba(${rs() < .5 ? '176,146,96' : '52,38,26'},.55)`; g.lineWidth = 1 + rs() * 2; const x = rs() * w, y = rs() * w, a = rs() * 6.3, l = 8 + rs() * 26; g.beginPath(); g.moveTo(x, y); g.quadraticCurveTo(x + Math.cos(a) * l * .5 + 4, y + Math.sin(a) * l * .5, x + Math.cos(a) * l, y + Math.sin(a) * l); g.stroke(); } });
const soilT = texOf(soilC), GT = 9; soilT.repeat.set(260 / GT, 260 / GT); const soilB = texOf(soilC, false); soilB.repeat.copy(soilT.repeat);
const groundM = mat(0xffffff, { map: soilT, bumpMap: soilB, bumpScale: 1.6, roughness: .95 }), ground = new THREE.Mesh(new THREE.PlaneGeometry(260, 260), groundM); ground.rotation.x = -Math.PI / 2; ground.receiveShadow = true; scene.add(ground);
// 落ち葉・小石・こけ・草・きのこ・どんぐり・小枝
const leafG = (() => { const nl = 14, nw = 6, P = [], C = [], I = []; for (let i = 0; i <= nl; i++) for (let j = 0; j <= nw; j++) { const u = i / nl, s = j / nw * 2 - 1, w = 1.05 * Math.pow(Math.sin(Math.PI * Math.pow(u, .82)), .75) * (1 + .05 * Math.sin(u * 40)), y = .16 * s * s * (1 + u) + .5 * Math.pow(u - .45, 2) + .05 * Math.sin(u * 9 + s * 2); P.push((u - .5) * 4.6, y + .02, s * w); const mid = Math.abs(s) < .05, vein = Math.abs(((u * 7 + Math.abs(s) * .9) % 1) - .5) < .09; const c = mid ? 1.28 : vein ? 1.12 : .86 + .14 * Math.sin(u * 17 + s * 5); C.push(c, c, c); } for (let i = 0; i < nl; i++) for (let j = 0; j < nw; j++) { const a = i * (nw + 1) + j, b = a + nw + 1; I.push(a, a + 1, b, a + 1, b + 1, b); } const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(C, 3)); g.setIndex(I); g.computeVertexNormals(); return g; })();
const rockG = (() => { const g = new THREE.IcosahedronGeometry(1, 2), p = g.attributes.position; for (let i = 0; i < p.count; i++) { V1.fromBufferAttribute(p, i); const n = 1 + .16 * Math.sin(V1.x * 3.1 + V1.y * 2) + .1 * Math.sin(V1.z * 5 + 1); p.setXYZ(i, V1.x * n, V1.y * n * .62, V1.z * n * .85); } g.computeVertexNormals(); return g; })();
const cone = new THREE.ConeGeometry(.5, 1, 4, 1, true), mossG = merge(Array.from({ length: 34 }, () => { const a = rs() * TAU, r = Math.sqrt(rs()) * .75, h = .22 + rs() * .3 * (1.1 - r); return [cone, T(Math.cos(a) * r, h / 2, Math.sin(a) * r, (rs() - .5) * .8, 0, (rs() - .5) * .8, .11, h, .11), (x, y) => tc.setHSL(.24 + rs() * .02, .52, .17 + y * .5)]; }).concat([[new THREE.SphereGeometry(.78, 12, 4, 0, TAU, 0, Math.PI / 2), T(0, -.02, 0, 0, 0, 0, 1, .22, 1), 0x4c6b2a]]));
const blade = (h, b, w) => { const P = [], n = 6; for (let i = 0; i < n; i++) { const u = i / n, u2 = (i + 1) / n, W = w * (1 - u * .9), W2 = w * (1 - u2 * .97), X = b * u * u, X2 = b * u2 * u2; P.push(X, h * u, -W, X, h * u, W, X2, h * u2, -W2, X, h * u, W, X2, h * u2, W2, X2, h * u2, -W2); } const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.computeVertexNormals(); return g; };
const grassG = merge(Array.from({ length: 8 }, (_, i) => [blade(3 + rs() * 4.5, 1 + rs() * 2.4, .09 + rs() * .06), T((rs() - .5) * .8, 0, (rs() - .5) * .8, 0, rs() * TAU, 0), (x, y) => tc.setHSL(.23 + i * .006, .5, .2 + Math.min(.24, y * .05))]));
const mushG = merge([[new THREE.CylinderGeometry(.16, .24, 1.5, 14), T(0, .75, 0), 0xf0e6d2], [new THREE.SphereGeometry(.85, 24, 12, 0, TAU, 0, Math.PI * .5), T(0, 1.35, 0, 0, 0, 0, 1, .72, 1), (x, y) => tc.setHSL(.06, .62, .34 + y * .06)], [new THREE.CylinderGeometry(.85, .5, .1, 24), T(0, 1.32, 0), 0xe6d3b3]]);
const acornG = merge([[new THREE.SphereGeometry(.62, 20, 14), T(.35, .58, 0, 0, 0, 0, 1.35, 1, 1), (x) => tc.setHSL(.075, .55, .27 + x * .06)], [new THREE.SphereGeometry(.7, 20, 10, 0, TAU, 0, Math.PI / 2), T(-.12, .58, 0, 0, 0, Math.PI / 2, 1), 0x7a5c38], [new THREE.CylinderGeometry(.07, .09, .4, 8), T(-.95, .6, 0, 0, 0, Math.PI / 2), 0x5e452a]]);
const twigG = merge([[new THREE.CylinderGeometry(.11, .17, 6, 9), T(0, .16, 0, 0, 0, Math.PI / 2), 0x6b523a], [new THREE.CylinderGeometry(.06, .1, 1.8, 8), T(1, .3, .6, .9, 0, 1.0), 0x75593e]]);
const P0 = 46, KINDS = [
  { g: leafG, m: mat(0xffffff, { vertexColors: true, side: THREE.DoubleSide, roughness: .62 }), n: 58, s: [.7, 1.35], r: 1.9, col: [0xb8733a, 0xd29a45, 0x9a5a2c, 0x7f7a36, 0xc4643a, 0xa98552], tilt: .16 },
  { g: rockG, m: mat(0xffffff, { roughness: .8 }), n: 58, s: [.12, .62], r: .5, col: [0x9b978c, 0x7f7d76, 0xb6ab96, 0x6d6a66], y: .02 },
  { g: mossG, m: mat(0xffffff, { vertexColors: true, roughness: .95 }), n: 72, s: [.6, 1.7], nos: 1, r: .9, col: [0xffffff, 0xe8f0c8, 0xd6e6b0] },
  { g: grassG, m: mat(0xffffff, { vertexColors: true, side: THREE.DoubleSide, roughness: .6 }), n: 34, s: [.7, 1.3], r: .6, col: [0xffffff, 0xeaf3c4] },
  { g: mushG, m: mat(0xffffff, { vertexColors: true, roughness: .5 }), n: 9, s: [.8, 1.7], r: 1, col: [0xffffff] },
  { g: acornG, m: mat(0xffffff, { vertexColors: true, roughness: .38, envMap: ENV, envMapIntensity: .5 }), n: 10, s: [.8, 1], r: 1.2, col: [0xffffff] },
  { g: twigG, m: mat(0xffffff, { vertexColors: true, roughness: .9 }), n: 13, s: [.7, 1.3], r: 2.6, col: [0xffffff, 0xd8c8b8] },
];
for (const K of KINDS) { K.im = new THREE.InstancedMesh(K.g, K.m, K.n); K.im.castShadow = !K.nos; K.im.receiveShadow = true; K.im.frustumCulled = false; scene.add(K.im); K.it = Array.from({ length: K.n }, (_, i) => { K.im.setColorAt(i, tc.setHex(K.col[i % K.col.length])); return { x: rs() * P0, z: rs() * P0, a: rs() * TAU, s: lerp(K.s[0], K.s[1], Math.pow(rs(), 1.6)), tx: (rs() - .5) * (K.tilt || 0) * 2, tz: (rs() - .5) * (K.tilt || 0) * 2, k: 1, ok: true, cx: 0, cz: 0 }; }); }
let blockers = [], dirtyB = true;   // blockers: [x1,z1,x2,z2,はば]
function segD(x, z, b) { const dx = b[2] - b[0], dz = b[3] - b[1], l = dx * dx + dz * dz || 1, t = clamp(((x - b[0]) * dx + (z - b[1]) * dz) / l); return Math.hypot(x - b[0] - dx * t, z - b[1] - dz * t) - b[4]; }
function decor(fx, fz, dt) {
  for (const K of KINDS) { let ch = dirtyB; for (let i = 0; i < K.n; i++) { const o = K.it[i], cx = Math.round((fx - o.x) / P0), cz = Math.round((fz - o.z) / P0); if (cx !== o.cx || cz !== o.cz || dirtyB) { const mv = cx !== o.cx || cz !== o.cz; o.cx = cx; o.cz = cz; o.X = o.x + cx * P0; o.Z = o.z + cz * P0; o.ok = !blockers.some(b => segD(o.X, o.Z, b) < K.r * o.s * .9); if (mv) o.k = o.ok ? 1 : 0; ch = true; } const g = o.ok ? 1 : 0; if (Math.abs(o.k - g) > .002) { o.k += (g - o.k) * Math.min(1, dt * 7); ch = true; } else o.k = g; if (ch) { Q.setFromEuler(E.set(o.tx, o.a, o.tz)); K.im.setMatrixAt(i, m4.compose(V1.set(o.X, (K.y || 0) - (1 - o.k) * .4, o.Z), Q, V2.setScalar(Math.max(.0001, o.k * o.s)))); } } if (ch) K.im.instanceMatrix.needsUpdate = true; }
  dirtyB = false; ground.position.set(Math.round(fx / GT) * GT, 0, Math.round(fz / GT) * GT); ground.position.y = 0; dome.position.set(fx, -2, fz);
}
// 光のつぶ（ただよう ほこり）
const moteN = REDUCE ? 0 : 70, moteG = new THREE.BufferGeometry(), moteP = new Float32Array(moteN * 3), moteS = Array.from({ length: moteN }, () => [rs() * 14 - 7, rs() * 4 + .2, rs() * 14 - 7, rs() * 7]); moteG.setAttribute('position', new THREE.BufferAttribute(moteP, 3)); const motes = new THREE.Points(moteG, new THREE.PointsMaterial({ size: .06, map: texOf(cvs(32, 32, g => { const q = g.createRadialGradient(16, 16, 0, 16, 16, 16); q.addColorStop(0, 'rgba(255,255,255,1)'); q.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = q; g.fillRect(0, 0, 32, 32); })), color: 0xfff6cf, transparent: true, opacity: .7, depthWrite: false })); motes.frustumCulled = false; scene.add(motes);

/* ---------- 迷路の部品（1cmごとの かべと床が、順に せり上がる） ---------- */
const W = .7, WH = .42, TH = .16;
const wallG = (() => { const r = .05, s = new THREE.Shape(); s.moveTo(-TH / 2, 0); s.lineTo(-TH / 2, WH - r); s.absarc(-TH / 2 + r, WH - r, r, Math.PI, Math.PI / 2, true); s.absarc(TH / 2 - r, WH - r, r, Math.PI / 2, 0, true); s.lineTo(TH / 2, 0); const g = new THREE.ExtrudeGeometry(s, { depth: 1, bevelEnabled: false, curveSegments: 4 }); g.rotateY(Math.PI / 2); g.translate(-.5, 0, 0); return g; })();
const woodT = texOf(cvs(256, 256, (g, w) => { g.fillStyle = '#e3c08c'; g.fillRect(0, 0, w, w); for (let i = 0; i < 70; i++) { g.strokeStyle = `rgba(${rs() < .5 ? '160,112,62' : '250,226,184'},${.12 + rs() * .22})`; g.lineWidth = .8 + rs() * 2.4; const y = rs() * w; g.beginPath(); g.moveTo(0, y); g.bezierCurveTo(w * .3, y + 6 * rs(), w * .6, y - 6 * rs(), w, y); g.stroke(); } }));
const floorT = texOf(cvs(256, 256, (g, w) => { g.fillStyle = '#f3ead8'; g.fillRect(0, 0, w, w); for (let i = 0; i < 900; i++) { g.fillStyle = `rgba(${rs() < .5 ? '150,128,96' : '255,255,255'},.16)`; g.fillRect(rs() * w, rs() * w, 1 + rs() * 4, 1); } g.fillStyle = 'rgba(70,110,125,.75)'; g.fillRect(0, 0, 5, w * .2); g.fillRect(0, w * .8, 5, w * .2); }));   // 1cmごとの目もり
const MAXB = 900, walls = new THREE.InstancedMesh(wallG, mat(0xffffff, { map: woodT, roughness: .7 }), MAXB), floors = new THREE.InstancedMesh(new THREE.BoxGeometry(1, .05, 1), mat(0xffffff, { map: floorT, roughness: .9 }), MAXB); walls.castShadow = walls.receiveShadow = floors.receiveShadow = true; walls.frustumCulled = floors.frustumCulled = false; scene.add(walls, floors);
let pieces = [], now = 0;
const rt = d => [-d[1], d[0]];   // 向き [fx,fz] の右手がわ
const yawOf = d => Math.atan2(-d[1], d[0]);
const add = (p, d, k) => [p[0] + d[0] * k, p[1] + d[1] * k];
function piece(blocks, seg) { const p = { b: blocks, born: now, die: 1e9, seg }; pieces.push(p); dirtyB = true; return p; }
function run(list, a, d, len, off, isWall, del = 0) { const n = Math.max(1, Math.round(len)), l = len / n, y = yawOf(d), s = rt(d); for (let i = 0; i < n; i++) { const c = add(add(a, d, (i + .5) * l), s, off); list.push({ w: isWall, x: c[0], z: c[1], y, l, dl: del + i * .035 }); } }
function corridor(P, d, len, del = 0, openEnd = 0) { const L = []; const a = add(P, d, W), l = len - W * 2 + openEnd; run(L, a, d, l, W + TH / 2, true, del); run(L, a, d, l, -W - TH / 2, true, del); run(L, a, d, l, 0, false, del); const e = add(P, d, len + openEnd); return piece(L, [P[0], P[1], e[0], e[1], W + .5]); }
function junction(Q0, d, type, del = 0) {   // type: 'T'／1＝右だけ／-1＝左だけ／'open'
  const L = [], s = rt(d); L.push({ w: 0, x: Q0[0], z: Q0[1], y: yawOf(d), l: W * 2, wd: W * 2, dl: del }); if (type !== 'open') { const c = add(Q0, d, W + TH / 2), a = add(c, s, -W - TH); run(L, a, s, (W + TH) * 2, 0, true, del + .05); }
  if (type === 1 || type === -1) { const a = add(add(Q0, s, -type * (W + TH / 2)), d, -W); run(L, a, d, W * 2, 0, true, del + .05); } return piece(L, [Q0[0], Q0[1], Q0[0], Q0[1], W + .6]);
}
function drawMaze() { let nw = 0, nf = 0; pieces = pieces.filter(p => { const gone = now > p.die + 1; if (gone) dirtyB = true; return !gone; }); for (const p of pieces) for (const b of p.b) { const up = clamp((now - p.born - b.dl) / .45), dn = clamp((now - p.die - b.dl * .5) / .5), k = (REDUCE ? up : ease.back(up)) * (1 - ease.in(dn)); Q.setFromAxisAngle(Y, b.y); if (b.w) { if (nw < MAXB) walls.setMatrixAt(nw++, m4.compose(V1.set(b.x, .05 - (1 - k) * .55, b.z), Q, V2.set(b.l, 1, 1))); } else if (nf < MAXB) floors.setMatrixAt(nf++, m4.compose(V1.set(b.x, .028 - (1 - Math.min(1, k)) * .12, b.z), Q, V2.set(b.l, 1, b.wd || W * 2))); } walls.count = nw; floors.count = nf; walls.instanceMatrix.needsUpdate = floors.instanceMatrix.needsUpdate = true; }

/* ---------- 歩く道すじ（頭が通った線を、体の節が追いかける） ---------- */
const bez = (a, b, c, d, n = 26) => { const P = [[a[0], a[1]]], S = [0]; for (let i = 1; i <= n; i++) { const t = i / n, u = 1 - t, x = u * u * u * a[0] + 3 * u * u * t * b[0] + 3 * u * t * t * c[0] + t * t * t * d[0], z = u * u * u * a[1] + 3 * u * u * t * b[1] + 3 * u * t * t * c[1] + t * t * t * d[1], q = P[i - 1]; S.push(S[i - 1] + Math.hypot(x - q[0], z - q[1])); P.push([x, z]); } return { P, S, len: S[n], end: d }; };
const line = (a, b) => ({ P: [a, b], S: [0, Math.hypot(b[0] - a[0], b[1] - a[1])], len: Math.hypot(b[0] - a[0], b[1] - a[1]), end: b });
const at = (p, s) => { if (s <= 0) return p.P[0]; if (s >= p.len) return p.end; let i = 1; while (p.S[i] < s) i++; const k = (s - p.S[i - 1]) / (p.S[i] - p.S[i - 1] || 1); return [lerp(p.P[i - 1][0], p.P[i][0], k), lerp(p.P[i - 1][1], p.P[i][1], k)]; };
class Walker {
  constructor(p, d) { this.ds = .025; this.reset(p, d); }
  reset(p, d) { this.h = []; const n = Math.ceil(2.4 / this.ds); for (let i = n; i >= 0; i--) this.h.push([p[0] - d[0] * i * this.ds, p[1] - d[1] * i * this.ds, yawOf(d)]); this.s = 0; this.base = -n; this.q = []; this.u = 0; this.rem = 0; this.total = 0; this.pause = 0; this.cap = 700; this.trail = []; }
  get head() { return this.h[this.h.length - 1]; }
  move(d) {   // 頭を d だけ進める。道がなくなったら onEmpty
    this.rem += d; let moved = 0;
    while (this.rem >= this.ds) { if (!this.q.length) { this.onEmpty(); if (!this.q.length || this.pause > 0) { this.rem = 0; break; } } this.rem -= this.ds; this.u += this.ds; moved += this.ds; const p = this.q[0], c = at(p, this.u), l = this.head; const dx = c[0] - l[0], dz = c[1] - l[1]; const y = Math.hypot(dx, dz) > 1e-5 ? Math.atan2(-dz, dx) : l[2]; this.h.push([c[0], c[1], l[2] + wrapA(y - l[2]) * .22]); this.s++; if (this.h.length > this.cap) { this.h.shift(); this.base++; } if (this.u >= p.len) { this.u = 0; this.q.shift(); if (p.done) p.done(); if (this.pause > 0) { this.rem = 0; break; } } }
    this.total += moved; return moved;
  }
  at(back) { const f = this.h.length - 1 - back / this.ds, i = clamp(Math.floor(f), 0, this.h.length - 2), k = clamp(f - i), a = this.h[i], b = this.h[i + 1]; return [lerp(a[0], b[0], k), lerp(a[1], b[1], k), a[2] + wrapA(b[2] - a[2]) * k]; }
}
const bug = makeMushi({ env: ENV }); scene.add(bug.root); const HX = SEGS[0].x;   // 頭の節までの長さ
const wk = new Walker([-5, 0], [1, 0]);
const S = { mode: 'maze', view: 'follow', gait: 0, go: 0, k: 0, spin: 0, slide: 0, roll: null, manual: false, look: 'normal', psi: 0, lastPsi: null, speed: 0, feel: .4, intro: 0, t: 0, legL: 0, legR: 0 };

/* ---------- ①1匹の迷路 ---------- */
const Z = { n: 0, turns: [], state: '', d: [1, 0], Q: [0, 0], arms: null, wait: 0 };
// 分かれ道の矢印（どちらへ行くかの割合）
const signTex = () => { const c = document.createElement('canvas'); c.width = 256; c.height = 128; const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return { c, t }; };
function sign() { const { c, t } = signTex(), m = new THREE.Sprite(new THREE.SpriteMaterial({ map: t, transparent: true, depthTest: false, fog: false })); m.renderOrder = 9; m.scale.set(1.5, .75, 1); m.visible = false; scene.add(m); m.set = (a, b, col) => { const g = c.getContext('2d'); g.clearRect(0, 0, 256, 128); g.fillStyle = col; g.beginPath(); g.roundRect(4, 4, 248, 120, 30); g.fill(); g.fillStyle = '#fff'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.font = '900 46px "Hiragino Kaku Gothic ProN","Yu Gothic",Meiryo,sans-serif'; g.fillText(a, 128, b ? 40 : 66); if (b) { g.font = '800 40px "Hiragino Kaku Gothic ProN","Yu Gothic",Meiryo,sans-serif'; g.fillText(b, 128, 90); } t.needsUpdate = true; }; m.k = 0; m.to = 0; return m; }
const sgA = sign(), sgB = sign();
const arrG = (() => { const s = new THREE.Shape(); s.moveTo(-.75, -.13); s.lineTo(.2, -.13); s.lineTo(.2, -.34); s.lineTo(.8, 0); s.lineTo(.2, .34); s.lineTo(.2, .13); s.lineTo(-.75, .13); const g = new THREE.ExtrudeGeometry(s, { depth: .05, bevelEnabled: true, bevelSize: .025, bevelThickness: .02, bevelSegments: 2 }); g.rotateX(-Math.PI / 2); return g; })();
const mkArr = c => { const m = new THREE.Mesh(arrG, mat(c, { emissive: c, emissiveIntensity: .35, roughness: .5 })); m.visible = false; m.castShadow = true; m.k = 0; m.to = 0; scene.add(m); return m; }, COLA = 0x1f8fa6, COLB = 0xe07a2f, arA = mkArr(COLA), arB = mkArr(COLB);
const popMesh = (m, dt, base = 1) => { m.k += (m.to - m.k) * Math.min(1, dt * 9); m.visible = m.k > .02; const q = m.k * base; if (m.isSprite) m.scale.set(1.5 * q, .75 * q, 1); else m.scale.set(q * (m.sx || 1), q, q * (m.sz || 1)); };
const trailG = new THREE.BufferGeometry(), trailP = new Float32Array(4000 * 3); trailG.setAttribute('position', new THREE.BufferAttribute(trailP, 3)); trailG.setDrawRange(0, 0); const dots = new THREE.InstancedMesh(new THREE.CylinderGeometry(.09, .09, .02, 10), new THREE.MeshBasicMaterial({ color: 0xd0452c }), 900); dots.frustumCulled = false; dots.count = 0; scene.add(dots); let dotN = 0, dotS = 0;
function mazeStart() {
  pieces = []; Z.turns = []; Z.wait = 0; Z.state = 'in'; Z.len = D.set.d; Z.N = D.set.n; Z.mood = D.set.mood; Z.first = D.set.first; Z.d = [1, 0]; dotN = 0; dots.count = 0; S.legL = S.legR = 0;
  const L0 = 4; wk.reset([-3.6, 0], Z.d); wk.q.push(line([-3.6, 0], [L0 - .1, 0])); wk.q[0].done = () => reach(true); Z.Q = [L0, 0]; Z.prev = corridor([0, 0], Z.d, L0); Z.J = junction(Z.Q, Z.d, Z.first, .1);
  const s = rt(Z.d), a = [s[0] * Z.first, s[1] * Z.first]; Z.arms = { [Z.first]: corridor(Z.Q, a, Z.len, .2) }; Z.forced = true; nextJ(a); bug.shell.color.setHex([0xffffff, 0xe9e2d6, 0xdde6ee, 0xf3ead6][Math.floor(Math.random() * 4)]); D.emit('one', { turns: [], N: Z.N, state: 'start' }); arA.to = arB.to = sgA.to = sgB.to = 0;
}
function nextJ(a) { Z.nQ = add(Z.Q, a, Z.len); const last = Z.turns.length + 1 > Z.N; Z.nJ = null; if (!last) { Z.nJ = junction(Z.nQ, a, 'T', .3 + Z.len * .03); const s = rt(a); Z.nArms = { 1: corridor(Z.nQ, s, Z.len, .4 + Z.len * .03), [-1]: corridor(Z.nQ, [-s[0], -s[1]], Z.len, .4 + Z.len * .03) }; } }
function reach(forced) {   // 頭が つきあたりに着いた：触角でさわってから、曲がる
  wk.pause = forced ? .3 : .55; Z.state = 'feel';
}
function decide() {
  const forced = Z.forced, last = forced ? 0 : Z.turns[Z.turns.length - 1].dir; let dir = Z.first; if (!forced) { const p = D.p(Z.len, Z.mood); dir = Math.random() < p ? -last : last; }
  const alt = forced ? null : dir === -last, s = rt(Z.d), a = [s[0] * dir, s[1] * dir], p0 = wk.head, off = .24 + Math.random() * .08; if (!forced) { nextJ2(a); }
  Z.turns.push({ dir, alt }); if (!forced && Z.arms[-dir]) Z.arms[-dir].die = now + .5; const old = Z.prev, oj = Z.J0; setTimeout(() => { }, 0); Z.kill = [old, oj]; Z.killS = wk.total + 2.1; Z.prev = Z.arms[dir]; Z.J0 = Z.J;
  // 外がわの かべにそって出て、だんだん真ん中へ
  const p1 = add(add(Z.Q, a, 1.0), Z.d, off), t = bez([p0[0], p0[1]], add([p0[0], p0[1]], Z.d, .16), add(p1, a, -.62), p1); wk.q.push(t);
  if (Z.nJ || forced) { const e = add(add(Z.Q, a, Z.len + .30 - .02), Z.d, (Math.random() - .5) * .16), m = bez(p1, add(p1, a, (Z.len - 1) * .35), add(e, a, -(Z.len - 1) * .35), e); m.done = () => reach(false); wk.q.push(m); }
  else { const e = add(add(Z.Q, a, Z.len + 3.2), Z.d, .1), m = bez(p1, add(p1, a, Z.len * .3), add(e, a, -Z.len * .3), e); m.done = () => { Z.state = 'end'; Z.wait = 0; }; wk.q.push(m); }
  // 矢印と札
  if (!forced) { const ch = alt ? arA : arB, ot = alt ? arB : arA; ch.to = 1.18; ot.to = 0; (alt ? sgA : sgB).to = 0; (alt ? sgB : sgA).to = 0; Z.off = wk.total + 1.6; }
  Z.d = a; Z.Q = Z.nQ; Z.J = Z.nJ; Z.arms = Z.nArms; Z.forced = false; Z.state = 'go'; Z.sh = 0; D.emit('one', { turns: Z.turns.slice(), N: Z.N, state: 'turn', alt }); dirtyB = true;
}
function nextJ2(a) { const q = Z.Q; nextJ(a); Z.Q = q; if (!Z.nJ) { /* さいごの道：出口 */ } }
function showArrows() { Z.off = 0;   // 次の分かれ道で、交互がわ・同じ向きがわの割合を見せる
  const last = Z.turns[Z.turns.length - 1].dir, s = rt(Z.d), p = D.p(Z.len, Z.mood); const put = (m, sg, dir, P, nm, col) => { const a = [s[0] * dir, s[1] * dir], c = add(Z.Q, a, 1.75); m.position.set(c[0], .1, c[1]); m.rotation.y = yawOf(a); m.sz = .55 + P * .9; m.sx = .8 + P * .35; m.k = 0; m.to = 1; const q = add(Z.Q, Z.d, .1); sg.b = [q[0], q[1], a[0], a[1]]; sg.position.set(q[0] + a[0], .85, q[1] + a[1]); sg.set(nm, Math.round(P * 100) + '%', col); sg.k = 0; sg.to = 1; };
  put(arA, sgA, -last, p, last > 0 ? '左（交互）' : '右（交互）', 'rgba(21,122,144,.93)'); put(arB, sgB, last, 1 - p, last > 0 ? '右（同じ）' : '左（同じ）', 'rgba(201,97,27,.93)');
}
function mazeStep(dt) {
  if (Z.state === 'end') { Z.wait += dt; if (!Z.said) { Z.said = 1; D.emit('one', { turns: Z.turns.slice(), N: Z.N, state: 'end' }); } if (Z.wait > 3.4 && S.k < .02) { Z.said = 0; S.flash = 1; mazeStart(); snapCam(); } return 0; }
  const real = Z.mood === 'nige' ? .89 : .66, f = clamp(Z.len / real / 3.4, 1.9, 12); D.fast = f; let sp = real * f; if (Z.state === 'in') sp = Math.min(sp, 1.7); const near = wk.q.length && wk.q[0].done && Z.state === 'go' ? wk.q[0].len - wk.u : 9; if (near < 2.4) sp = Math.min(sp, Math.max(1.5, sp * (.3 + near * .3)));
  if (wk.pause > 0) { wk.pause -= dt; S.feel = 1.5; if (wk.pause <= 0) decide(); return 0; } S.feel = .45;
  if (Z.state === 'go' && !Z.sh && near < 3.6) { Z.sh = 1; if (Z.J && Z.turns.length) showArrows(); }
  if (Z.kill && wk.total > Z.killS) { Z.kill.forEach(p => { if (p) p.die = now; }); Z.kill = null; } if (Z.off && wk.total > Z.off) { arA.to = arB.to = sgA.to = sgB.to = 0; Z.off = 0; }
  return sp;
}
wk.onEmpty = () => { if (S.mode === 'roll') ringPath(); };

/* ---------- ②丸くなる（丸い道を のんびり歩く） ---------- */
const RR = 6; let ringA = 0; function ringPath() { const n = 40, P = [], st = [0]; for (let i = 0; i <= n; i++) { const a = ringA + i / n * TAU / 2; P.push([Math.sin(a) * RR, Math.cos(a) * RR]); if (i) st.push(st[i - 1] + Math.hypot(P[i][0] - P[i - 1][0], P[i][1] - P[i - 1][1])); } ringA += TAU / 2; wk.q.push({ P, S: st, len: st[n], end: P[n] }); }
function rollStart() { pieces = []; ringA = 0; wk.reset([0, RR], [1, 0]); ringPath(); arA.to = arB.to = sgA.to = sgB.to = 0; dots.count = 0; }
const stick = new THREE.Group(); { const m = new THREE.Mesh(new THREE.CylinderGeometry(.045, .09, 3.4, 10), mat(0x8a6a45)); m.position.y = 1.7; m.castShadow = true; const t = new THREE.Mesh(new THREE.SphereGeometry(.055, 10, 8), mat(0xa88658)); stick.add(m, t); stick.visible = false; scene.add(stick); }
let stickT = 9;
function poke() {
  if (S.mode === 'place' || (S.mode === 'maze' && S.view === 'many')) return; if (S.manual) { S.manual = false; }
  stickT = 0; if (!S.roll) S.roll = { t: 0, k0: S.k, ph: 'in' }; else if (S.roll.ph === 'out') { S.roll = { t: 0, k0: S.k, ph: 'in' }; } else { S.roll.t = Math.max(0, S.roll.t - 1.6); S.roll.kick = (S.roll.kick || 0) + 1; S.rock = 0; } D.emit('poke');
}
function rollStep(dt) {
  if (S.manual) { S.k += (S.manualK - S.k) * Math.min(1, dt * 12); S.spin *= 1 - Math.min(1, dt * 6); return; }
  if (S.look !== 'normal' && S.mode === 'roll' && !S.roll) { S.loop = (S.loop || 0) + dt; const u = (S.loop % 7.5) / 7.5; S.k = u < .12 ? 0 : u < .42 ? ease.io((u - .12) / .30) : u < .62 ? 1 : 1 - ease.io((u - .62) / .38); return; }
  const r = S.roll; if (!r) { S.k += (0 - S.k) * Math.min(1, dt * 4); return; } r.t += dt;
  if (r.ph === 'in') { const u = clamp((r.t - .07) / .5); S.k = lerp(r.k0, 1, ease.out(u)); if (u >= 1) { r.ph = 'hold'; r.t = 0; S.rock = 0; } }
  else if (r.ph === 'hold') { S.k = 1; S.rock = (S.rock || 0) + dt; S.spin = REDUCE ? 0 : .5 * Math.exp(-1.5 * S.rock) * Math.sin(5.2 * S.rock); if (r.t > 3) { r.ph = 'out'; r.t = 0; S.spin = 0; } }
  else { const u = clamp(r.t / 2.6); S.k = 1 - (u < .25 ? ease.io(u / .25) * .16 : u < .4 ? .16 : .16 + .84 * ease.io((u - .4) / .6)); S.feel = 1.4; if (u >= 1) { S.roll = null; S.rest = .7; } }
}

/* ---------- ①100匹いっぺん ---------- */
const cr = crowd(120, { env: ENV }); scene.add(cr); const CR = { on: false, b: [], n: 0, alt: 0, same: 0, t: 0, done: false };
const trayG = new THREE.Group(); scene.add(trayG); trayG.visible = false; const tray = (c) => { const g = new THREE.Group(), f = new THREE.Mesh(new THREE.BoxGeometry(6.6, .08, 9.8), mat(c, { roughness: .95 })); f.receiveShadow = true; f.position.y = .04; g.add(f); for (const [w, d, x, z] of [[6.9, .18, 0, 4.95], [6.9, .18, 0, -4.95], [.18, 9.8, 3.36, 0], [.18, 9.8, -3.36, 0]]) { const b = new THREE.Mesh(new THREE.BoxGeometry(w, .34, d), mat(0xdab583, { roughness: .7 })); b.position.set(x, .17, z); b.castShadow = b.receiveShadow = true; g.add(b); } trayG.add(g); return g; }, trA = tray(0x5fb6c6), trB = tray(0xf0a767);
const lbA = v.label('', [0, 0, 0], { accent: true }), lbB = v.label('', [0, 0, 0]), lbF = v.label('', [0, 0, 0]); [lbA, lbB, lbF].forEach(l => l.show = false); lbA.el.style.cssText += 'font-size:15px;background:#157a90;border-color:#157a90'; lbB.el.style.cssText += 'font-size:15px;background:#c9611b;border-color:#c9611b;color:#fff';
function manyStart() {
  pieces = []; arA.to = arB.to = sgA.to = sgB.to = 0; dots.count = 0; const d = D.set.d, f = D.set.first, mood = D.set.mood; CR.d = d; CR.mood = mood; CR.first = f; CR.t = 0; CR.alt = CR.same = 0; CR.done = false; CR.on = true; CR.res = D.draw(100, d, mood);
  // 進む向き：はじめ -z がわへ見て 手前へ来る。T字が原点
  const D1 = [0, 1], D0 = f > 0 ? [1, 0] : [-1, 0];   // D0 で入って、f の向きに曲がると D1（手前向き）になる
  const T0 = [0, 0], J0 = add(T0, D1, -d), S0 = add(J0, D0, -7); corridor(add(J0, D0, -5), D0, 5); junction(J0, D0, f, .1); corridor(J0, D1, d, .1); junction(T0, D1, 'T', .1); const aAlt = [rt(D1)[0] * -f, 0], aSame = [rt(D1)[0] * f, 0]; corridor(T0, aAlt, 2.6, .2); corridor(T0, aSame, 2.6, .2);
  const cA = add(T0, aAlt, 2.6 - W + 3.45), cB = add(T0, aSame, 2.6 - W + 3.45); cA[1] = cB[1] = 4; trA.position.set(cA[0], 0, 4); trB.position.set(cB[0], 0, 4); trayG.visible = true;
  lbA.at(cA[0], .3, 9.6); lbB.at(cB[0], .3, 9.6); lbF.at(J0[0] + D0[0] * (SM ? 2.6 : 2.2), .5, J0[1] - .2); lbF.set(f > 0 ? 'ここで右へ曲げる' : 'ここで左へ曲げる'); lbA.set('交互 0匹'); lbB.set('同じ向き 0匹'); lbA.show = lbB.show = lbF.show = true; blockExtra = [[cA[0], -1, cA[0], 9, 3.9], [cB[0], -1, cB[0], 9, 3.9], [S0[0], S0[1], J0[0], J0[1], 1.3], [0, -1, 0, 11, 2.6], [-9, 10, 9, 10, 1]]; dirtyB = true;
  const slot = { a: 0, b: 0 }; CR.b = CR.res.map((alt, i) => { const o = (Math.random() - .5) * .5, s = alt ? aAlt : aSame, c = alt ? cA : cB, k = alt ? slot.a++ : slot.b++, col = k % 10, row = Math.floor(k / 10), sx = (col - 4.5) * .62, sz = (row - 4.5) * .94, e = [c[0] + sx, c[1] + sz], fwd = s, inn = [c[0] - s[0] * 3.1, (Math.random() - .5) * .5], r = add(J0, D0, -.15), P = [add(add(J0, D0, -7 - Math.random()), D1, o)];
    const segs = [line(P[0], add(r, D1, o * .8)), bez(add(r, D1, o * .8), add(add(r, D1, o * .8), D0, .4), add(add(J0, D1, 1.0), D0, .3 - .5), add(add(J0, D1, 1.0), D0, .28)), null]; const p2 = add(add(J0, D1, 1.0), D0, .28), p3 = [o * .8, -.15]; segs[2] = bez(p2, add(p2, D1, (d - 1.1) * .4), add(p3, D1, -(d - 1.1) * .4), p3); const p4 = add(add(T0, s, 1.1), D1, .24); segs.push(bez(p3, add(p3, D1, .35), add(p4, s, -.5), p4)); segs.push(bez(p4, add(p4, s, .6), add(inn, s, -.4), inn)); const w1 = [e[0], c[1] + (Math.random() - .5) * 1.2]; segs.push(bez(inn, add(inn, s, .5), [w1[0] - s[0] * .4, w1[1]], [lerp(inn[0], e[0], .6), lerp(inn[1], e[1], .35)])); const pp = segs[5].end; segs.push(bez(pp, [lerp(pp[0], e[0], .4), lerp(pp[1], e[1], .3)], [e[0], lerp(pp[1], e[1], .7)], e)); const len = segs.reduce((a, b) => a + b.len, 0), toT = segs[0].len + segs[1].len + segs[2].len + segs[3].len; return { alt, segs, len, toT, d0: i * .08 + Math.random() * .05, s: 0, yaw: yawOf(D0), ph: Math.random() * 6, cnt: false, sc: .72 + Math.random() * .12, end: Math.random() < .5 ? Math.PI / 2 : -Math.PI / 2 }; });
}
let blockExtra = [];
function manyStep(dt) {
  CR.t += dt; const sp = Math.max(3.4, (7 + CR.d + 4) / 4.2); let al = 0, fin = 0; CR.b.forEach((b, i) => { const t = CR.t - b.d0; if (t < 0) { cr.put(i, 0, 0, 0, 0, 0, .0001); return; } if (b.s < b.len) { b.s = Math.min(b.len, b.s + sp * dt * (b.len - b.s < 1.5 ? .55 : 1)); let u = b.s, j = 0; while (j < b.segs.length - 1 && u > b.segs[j].len) { u -= b.segs[j].len; j++; } const p = at(b.segs[j], u), q = b.p || p, dx = p[0] - q[0], dz = p[1] - q[1]; if (Math.hypot(dx, dz) > .004) b.yaw += wrapA(Math.atan2(-dz, dx) - b.yaw) * Math.min(1, dt * 14); b.p = p; b.ph += dt * 26; b.mv = 1; if (!b.cnt && b.s >= b.toT) { b.cnt = true; b.alt ? CR.alt++ : CR.same++; } } else { b.mv *= .8; b.yaw += wrapA(b.end - b.yaw) * Math.min(1, dt * 5); fin++; } cr.put(i, b.p[0], b.p[1], b.yaw + Math.sin(b.ph * .5) * .05 * b.mv, b.ph, b.mv, b.sc, .05); });
  cr.done(CR.b.length); lbA.set('交互 ' + CR.alt + '匹'); lbB.set('同じ向き ' + CR.same + '匹'); lbF.show = CR.t < 7 && CR.d < 22; D.emit('manyLive', { alt: CR.alt, same: CR.same }); if (!CR.done && fin === CR.b.length) { CR.done = true; D.emit('many', { alt: CR.alt, same: CR.same, d: CR.d, mood: CR.mood }); }
}
/* ---------- ③好きな場所 ---------- */
const PX = 7, PZ = 4.4, ps = new PlaceSim(40, PX, PZ), pg = new THREE.Group(); scene.add(pg); pg.visible = false; const half = [0, 1].map(i => {
  const s = i ? 1 : -1, g = new THREE.Group(); g.position.x = s * PX / 2; pg.add(g); const fm = mat(0xd9c092, { map: soilT.clone(), bumpMap: soilB.clone(), bumpScale: 1, envMap: ENV, envMapIntensity: .0 }); fm.map.repeat.set(1, 1.2); fm.bumpMap.repeat.set(1, 1.2); fm.map.needsUpdate = fm.bumpMap.needsUpdate = true; const f = new THREE.Mesh(new THREE.BoxGeometry(PX, .12, PZ * 2), fm); f.position.y = .06; f.receiveShadow = true; g.add(f);
  const dr = new THREE.InstancedMesh(new THREE.SphereGeometry(1, 12, 8), new THREE.MeshPhysicalMaterial({ color: 0x6fb4d2, roughness: .06, transparent: true, opacity: .55, envMap: ENV, envMapIntensity: .8, clearcoat: .6 }), 80), ds = Array.from({ length: 80 }, () => [(rs() - .5) * PX * .94, (rs() - .5) * PZ * 1.9,   .05 + Math.pow(rs(), 2.4) * .2]); g.add(dr);
  const ms = new THREE.InstancedMesh(mossG, KINDS[2].m, 9); ms.castShadow = ms.receiveShadow = true; const mp = Array.from({ length: 9 }, (_, j) => [(rs() - .5) * PX * .9, (j % 2 ? 1 : -1) * (PZ - .35 - rs() * .3), .5 + rs() * .5]); g.add(ms);
  const st = new THREE.InstancedMesh(rockG, KINDS[1].m, 14); st.castShadow = st.receiveShadow = true; const sp = Array.from({ length: 14 }, (_, j) => [(rs() - .5) * PX * .9, (j % 2 ? 1 : -1) * (PZ - .3 - rs() * .3), .1 + rs() * .2]); g.add(st);
  const roof = new THREE.Group(), rp = new THREE.Mesh(new THREE.BoxGeometry(PX - .1, .1, PZ * 2 - .1), new THREE.MeshStandardMaterial({ color: 0x18222f, transparent: true, opacity: .55, roughness: .8, depthWrite: false })); roof.add(rp); for (const x of [-1, 1]) for (const z of [-1, 1]) { const c = new THREE.Mesh(new THREE.CylinderGeometry(.09, .09, 1.7, 10), mat(0x7b5b3a)); c.position.set(x * (PX / 2 - .2), -.85, z * (PZ - .2)); roof.add(c); } g.add(roof);
  const beam = new THREE.Mesh(new THREE.CylinderGeometry(1.1, 3.6, 7, 40, 1, true), new THREE.MeshBasicMaterial({ color: 0xfff2b8, transparent: true, opacity: .13, blending: THREE.AdditiveBlending, side: THREE.DoubleSide, depthWrite: false, fog: false })); beam.position.y = 3.6; g.add(beam); const pool = new THREE.Mesh(new THREE.CircleGeometry(3.5, 48), new THREE.MeshBasicMaterial({ color: 0xfff0b0, transparent: true, opacity: .22, blending: THREE.AdditiveBlending, depthWrite: false })); pool.rotation.x = -Math.PI / 2; pool.position.y = .135; pool.scale.set(.95, 1.2, 1); g.add(pool);
  return { s, g, fm, dr, ds, ms, mp, st, sp, roof, rp, beam, pool, w: i ? 0 : 1, d: 0, lw: -1 }; });
for (const [w, d, x, z] of [[PX * 2 + .5, .25, 0, PZ + .12], [PX * 2 + .5, .25, 0, -PZ - .12], [.25, PZ * 2 + .5, PX + .12, 0], [.25, PZ * 2 + .5, -PX - .12, 0]]) { const b = new THREE.Mesh(new THREE.BoxGeometry(w, .55, d), mat(0xdab583, { map: woodT, roughness: .7 })); b.position.set(x, .27, z); b.castShadow = b.receiveShadow = true; pg.add(b); }
{ const b = new THREE.Mesh(new THREE.BoxGeometry(.07, .03, PZ * 2), mat(0xffffff)); b.position.y = .13; pg.add(b); }
const lbL = v.label('', [-PX / 2, 0, -PZ - .3]), lbR = v.label('', [PX / 2, 0, -PZ - .3]); lbL.show = lbR.show = false; const cSand = new THREE.Color(0xe7cd9c), cWet = new THREE.Color(0x7a5f45);
function placeStart() { pieces = []; ps.reset(); arA.to = arB.to = sgA.to = sgB.to = 0; dots.count = 0; pg.visible = true; lbL.show = lbR.show = true; blockExtra = [[-PX, 0, PX, 0, PZ + .7], [-PX, -PZ, PX, -PZ, 1], [-PX, PZ, PX, PZ, 1]]; dirtyB = true; placeSet(); }
function placeSet() { ps.L = D.set.L; ps.R = D.set.R; ps.hist = []; for (const m of ps.b) if (m.rest > 0) m.rest = Math.random() * 1.2; }
function placeStep(dt) {
  dt *= 2.2; const n = Math.max(1, Math.ceil(dt / .03)); for (let i = 0; i < n; i++) ps.step(dt / n); ps.b.forEach((m, i) => cr.put(i, m.x, m.z, m.yaw + Math.sin(m.ph * .5) * .05 * m.go, m.ph, m.go, m.s, .12)); cr.done(ps.n);
  half.forEach((h, i) => { const q = i ? D.set.R : D.set.L; h.w += ((q.wet ? 1 : 0) - h.w) * Math.min(1, dt * 4); h.d += ((q.dark ? 1 : 0) - h.d) * Math.min(1, dt * 4); if (Math.abs(h.w - h.lw) > .003) { h.lw = h.w; h.fm.color.lerpColors(cSand, cWet, h.w); h.fm.roughness = lerp(.98, .42, h.w); h.fm.envMapIntensity = h.w * .55; h.ds.forEach((p, j) => { const k = Math.max(.0001, p[2] * clamp(h.w * 1.5 - (j % 9) * .05)); h.dr.setMatrixAt(j, m4.compose(V1.set(p[0], .125, p[1]), Q.identity(), V2.set(k, k * .45, k))); }); h.dr.instanceMatrix.needsUpdate = true; h.mp.forEach((p, j) => h.ms.setMatrixAt(j, m4.compose(V1.set(p[0], .1, p[1]), Q.setFromAxisAngle(Y, j), V2.setScalar(Math.max(.0001, p[2] * h.w))))); h.ms.instanceMatrix.needsUpdate = true; h.sp.forEach((p, j) => h.st.setMatrixAt(j, m4.compose(V1.set(p[0], .13, p[1]), Q.setFromAxisAngle(Y, j * 2), V2.setScalar(Math.max(.0001, p[2] * (1 - h.w)))))); h.st.instanceMatrix.needsUpdate = true; }
    h.roof.visible = h.d > .02; h.roof.position.y = lerp(6, 1.75, ease.out(h.d)); h.rp.material.opacity = .52 * h.d; h.beam.material.opacity = .15 * (1 - h.d); h.pool.material.opacity = .2 * (1 - h.d); h.beam.visible = h.pool.visible = h.d < .98; });
  const nm = (q, c) => (q.wet ? '💧しめった' : '☀かわいた') + (SM ? '　' : '・' + (q.dark ? '暗い' : '明るい') + '　') + c + '匹', L = ps.left(); lbL.set(nm(D.set.L, L)); lbR.set(nm(D.set.R, ps.n - L)); D.emit('place', { left: L, n: ps.n, mean: ps.mean(), t: ps.t, ready: ps.hist.length > 40 });
}

/* ---------- 切りかえと、カメラ ---------- */
const PH = { follow: [3.5, .40], top: [15, 1.32], many: [SM ? 17.6 : 23, .74], roll: [2.35, .13], place: [SM ? 15.4 : 18.5, .92] };
function camSet(k, snap) { let [d, p] = PH[k]; if (k === 'top') d = Math.min(62, 8 + D.set.d * 1.9); if (k === 'follow' && SM) d = 2.8; if (k === 'many') d += Math.max(0, D.set.d - 8) * .42; goal.dist = d; goal.ph = p; S.want = null; if (snap) { cam.dist = d; cam.ph = p; } }
function base(psi) { return S.mode === 'maze' && S.view === 'follow' ? psi - Math.PI / 2 - .12 : S.mode === 'roll' ? psi + (S.look === 'cut' ? .0 : .55) : null; }
function snapCam() { S.psi = wk.at(HX)[2]; S.lastPsi = S.psi; const b = base(S.psi); if (b != null) { goal.th = cam.th = b; } }
function toNear() { const b = base(S.psi); if (b != null) { cam.th = b + wrapA(cam.th - b); goal.th = b; } }
function setMode(first) {
  S.mode = D.set.mode; S.view = D.set.view; S.roll = null; S.k = S.manual ? S.k : 0; S.spin = 0; S.look = 'normal'; bug.setLook('normal'); D.set.look = 'normal'; S.manual = false; trayG.visible = false; pg.visible = false; [lbA, lbB, lbF, lbL, lbR].forEach(l => l.show = false); cr.done(0); CR.on = false; blockExtra = []; lookLabels(false);
  const many = S.mode === 'maze' && S.view === 'many'; bug.root.visible = !(many || S.mode === 'place');
  if (many) { manyStart(); camSet('many'); goal.th = .0; cam.th = wrapA(cam.th); }
  else if (S.mode === 'maze') { mazeStart(); snapCam(); camSet(S.view); if (S.view === 'top') goal.th = cam.th = -Math.PI / 2; }
  else if (S.mode === 'roll') { rollStart(); snapCam(); camSet('roll'); S.rest = 0; }
  else { placeStart(); camSet('place'); goal.th = 0; cam.th = wrapA(cam.th); }
  if (first !== true) { S.jump = 1; } dirtyB = true;
}
const lk = [v.label('せなかの板（かたい）', [0, 0, 0]), v.label('板の下から すべり出た所', [0, 0, 0], { accent: true }), v.label('あしと触角は 中へ', [0, 0, 0]), v.label('頭', [0, 0, 0])]; function lookLabels(on) { lk.forEach(l => l.show = on); } lookLabels(false);
const plane = new THREE.Plane(new THREE.Vector3(0, 0, -1), 0);
D.on('mode', () => setMode()); D.on('view', () => setMode()); D.on('restart', () => { if (S.mode === 'maze') setMode(); }); D.on('poke', () => { }); D.on('doPoke', poke);
D.on('look', m => { S.look = m; S.loop = 0; S.roll = null; bug.setLook(m, plane); toNear(); goal.ph = m === 'cut' ? .06 : .13; goal.dist = m === 'normal' ? 2.35 : 2.0; }); D.on('k', k => { if (k == null) { S.manual = false; return; } S.manual = true; S.roll = null; S.manualK = k; }); D.on('place!', placeSet);
let td = null; el.addEventListener('pointerdown', e => { if (!e.target.closest('button')) td = [e.clientX, e.clientY, performance.now()]; }); el.addEventListener('pointerup', e => { if (td && Math.hypot(e.clientX - td[0], e.clientY - td[1]) < 9 && performance.now() - td[2] < 600) poke(); td = null; });

const fc = new THREE.Vector3(-4, .3, 0); let intro = REDUCE ? 9 : 0;
v.onFrame((t, dt) => {
  now += dt; S.t += dt; const fast = S.mode === 'maze' && S.view !== 'many', one = bug.root.visible; let gx = 0, gz = 0;
  if (one) {
    rollStep(dt); let sp = 0; const still = S.k > .02 || S.roll || (S.mode === 'roll' && S.look !== 'normal') || S.manual; if (S.rest > 0) S.rest -= dt; if (!still && !(S.rest > 0)) sp = S.mode === 'maze' ? mazeStep(dt) : .95; if (S.mode === 'roll' && !still) S.feel = .7;
    S.speed += (sp - S.speed) * Math.min(1, dt * 10); if (sp === 0) S.speed = Math.min(S.speed, .0 + S.speed * .8); const before = wk.head[2], mv = sp > 0 ? wk.move(S.speed * dt) : 0; S.go += ((mv > 0 || S.speed > .2 ? 1 : 0) - S.go) * Math.min(1, dt * 9); S.gait += Math.min(4.6 * TAU * dt, TAU * mv / bug.stride);
    const dy = wrapA(wk.head[2] - before); S.legL += Math.max(0, mv - dy * .25); S.legR += Math.max(0, mv + dy * .25);   // 左右のあしの線（間かく0.5cm・設定）が進んだ長さ。yaw が ふえる＝左へ曲がる
    const c = wk.at(HX); S.psi = c[2]; const fx = Math.cos(c[2]), fz = -Math.sin(c[2]), sl = S.spin * R; if (S.lastPsi == null) S.lastPsi = S.psi; const dp = wrapA(S.psi - S.lastPsi); S.lastPsi = S.psi; if (base(0) != null) { goal.th += dp; cam.th += dp * .0; }
    bug.update({ x: c[0] + fx * sl, z: c[1] + fz * sl, y: S.mode === 'maze' ? .05 * clamp((c[0] + .3) / .8 + (Z.turns.length ? 9 : 0)) : 0, yaw: c[2], k: S.k, gait: S.gait, go: S.go, feel: S.feel, t: S.t, spin: S.spin ? -S.spin : 0, pose: o => wk.at(HX - o) });
    gx = c[0]; gz = c[1]; if (S.mode === 'roll' && S.look === 'cut') { plane.normal.set(-Math.sin(c[2]), 0, -Math.cos(c[2])); plane.constant = c[0] * Math.sin(c[2]) + c[1] * Math.cos(c[2]); }
    if (S.mode === 'roll' && S.look !== 'normal') { const H = bug.S.H, lx = Math.sin(c[2]), lz = Math.cos(c[2]); lk[0].at(c[0] - fx * .15, H + .42, c[1] - fz * .15); lk[1].at(c[0] - fx * .12, H + .56, c[1] - fz * .12); lk[2].at(c[0] + lx * .8, -.02, c[1] + lz * .8); lk[0].show = S.k < .45; lk[1].show = S.k > .55; lk[2].show = S.k > .6; lk[3].show = S.k < .3; lk[3].at(c[0] + fx * .52, .42, c[1] + fz * .52); } else lookLabels(false);
    if (fast && S.view === 'top' && wk.total - dotS > .45 && mv > 0 && dotN < 900) { dotS = wk.total; dots.setMatrixAt(dotN++, m4.compose(V1.set(gx, .075, gz), Q.identity(), V2.setScalar(1))); dots.count = dotN; dots.instanceMatrix.needsUpdate = true; } if (wk.total < dotS) dotS = 0;
  } else if (S.mode === 'maze') { manyStep(dt); gz = (SM ? 2.9 : 1.9) - Math.max(0, D.set.d - 8) * .27; } else { placeStep(dt); gz = -.3; }
  if (stickT < 1.2) { stickT += dt; const c = wk.at(HX), k = stickT < .08 ? 1 - stickT / .08 : clamp((stickT - .2) / .5); stick.visible = stickT < .75; stick.position.set(c[0], bug.S.H + .30 + k * 1.6, c[1]); stick.rotation.set(Math.cos(S.psi) * -.35, 0, -.5); } else stick.visible = false;
  // かべの部品・矢印・飾り
  drawMaze(); for (const m of [sgA, sgB]) if (m.b) { const d = camera.position.distanceTo(V3.set(m.b[0], .85, m.b[1])), top = S.view === 'top', half = d * .344 * camera.aspect, lat = top ? Math.max(2.4, d * .1) : half * .56; m.f = top ? d / 9.5 : Math.min(half * .55, d * .165); m.position.set(m.b[0] + m.b[2] * lat, .85, m.b[1] + m.b[3] * lat); }
  [arA, arB, sgA, sgB].forEach(m => popMesh(m, dt, m.f || 1)); for (const m of [sgA, sgB]) if (m.visible) {   // 札が画面の左右から出ないように、はみ出す分だけ内がわへ寄せる
    camera.updateMatrixWorld(); camera.matrixWorldInverse.copy(camera.matrixWorld).invert(); const dp = V1.copy(m.position).applyMatrix4(camera.matrixWorldInverse).z * -1, w = Math.max(.1, dp) * .344 * camera.aspect, lim = w * .95 - m.scale.x * .5, x = V1.x; if (dp > .2 && Math.abs(x) > lim) m.position.add(V2.setFromMatrixColumn(camera.matrixWorld, 0).multiplyScalar(clamp(x, -lim, lim) - x)); } if (dirtyB) { blockers = pieces.filter(p => p.die > now).map(p => p.seg).concat(blockExtra); if (S.mode === 'roll') for (let i = 0; i < 24; i++) { const a = i / 24 * TAU, b = (i + 1) / 24 * TAU; blockers.push([Math.sin(a) * RR, Math.cos(a) * RR, Math.sin(b) * RR, Math.cos(b) * RR, .75]); } if (S.mode === 'maze') blockers.push([-9, 0, 0, 0, 1.0]); }
  // カメラ
  intro += dt; const ik = S.mode === 'maze' && S.view === 'follow' ? clamp((intro - 1.1) / 3.2) : 1, up = one ? lerp(.26, .34, ik) : 0, look = S.mode === 'maze' && S.view === 'follow' ? .55 * ik : 0; goal.tgt.set(gx + Math.cos(S.psi) * look * (one ? 1 : 0), up, gz - Math.sin(S.psi) * look * (one ? 1 : 0)); if (one) { const q = Math.min(1, dt * 9); cam.tgt.x += (goal.tgt.x - cam.tgt.x) * q; cam.tgt.z += (goal.tgt.z - cam.tgt.z) * q; }
  if (intro < 4.4 && S.mode === 'maze' && S.view === 'follow' && !S.jump) { const e = ease.io(ik), b = base(S.psi); goal.th = cam.th = lerp(b + Math.PI * .78, b, e); goal.ph = cam.ph = lerp(.09, PH.follow[1], e); goal.dist = cam.dist = lerp(1.75, SM ? 2.8 : PH.follow[0], e); }
  if (S.jump) { S.jump = 0; cam.tgt.copy(goal.tgt); cam.dist = goal.dist * 1.25; cam.ph = goal.ph; const b = base(S.psi); if (b != null) cam.th = goal.th - .35; else cam.th = goal.th + .3; }
  if (goal.ph < .035) goal.ph = .035; if (cam.ph < .035) cam.ph = .035;
  const far = cam.dist * Math.max(1, 1.6 / camera.aspect); scene.fog.near = Math.max(9, far * 1.15); scene.fog.far = Math.max(26, far * 2.4);
  const sr = clamp(far * .62, 2.6, 34), sc = sun.shadow.camera; if (Math.abs(sc.right - sr) > sr * .06) { sc.left = sc.bottom = -sr; sc.right = sc.top = sr; sc.near = 1; sc.far = 120; sc.updateProjectionMatrix(); sun.shadow.normalBias = .006 + sr * .0022; } sun.target.position.copy(cam.tgt); sun.position.set(cam.tgt.x - 18, 34, cam.tgt.z + 16);
  decor(cam.tgt.x, cam.tgt.z, dt); motes.visible = S.mode !== 'place' && far < 9; for (let i = 0; i < moteN; i++) { const m = moteS[i]; moteP[i * 3] = cam.tgt.x + ((m[0] - cam.tgt.x + Math.sin(S.t * .3 + m[3]) * .6) % 14 + 21) % 14 - 7; moteP[i * 3 + 1] = m[1] + Math.sin(S.t * .5 + m[3] * 2) * .3; moteP[i * 3 + 2] = cam.tgt.z + ((m[2] - cam.tgt.z + S.t * .12) % 14 + 21) % 14 - 7; } moteG.attributes.position.needsUpdate = true;
  D.frame && D.frame({ legL: S.legL, legR: S.legR, k: S.k, fast: D.fast });
});
setMode(true); D.ready = true; D.emit('ready');
Object.assign(window.__t = window.__t || {}, { S, Z, CR, ps, bug, v, poke, setMode, pieces: () => pieces.length, tri: () => renderer.info.render.triangles, calls: () => renderer.info.render.calls });
