// シミュラボ 3Dの教室（8m×8m）と、いすに座った子どもたち・先生の共通部品（2026-12-24〜。もとは kyoushitsu-3d.js）
// 使い方: import { classroom, seated, teacherFig, rows } from '../../assets/three/class3d.js';
//   const R = classroom(v);                         // 教室。R.boardCv に絵をかいて R.boardTex.needsUpdate = true。前（黒板）が -z、窓が -x
//   const K = seated(v.scene, rows(35), {}); K.top(i, 色); v.onFrame(t => K.place(t));   // K.kids[i] = { x, z, ry, turn, pit }
//   const Te = teacherFig(v.scene);                  // Te.g が本体、Te.aR などが手足、Te.head が頭
import * as THREE from './three.module.js';
import { merge, T, M, VC, tube, ball, bx, canvas, tex, wood, seeded } from './people3d.js';
const PI = Math.PI, C3 = h => new THREE.Color(h), clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x)), rnd = seeded(20261224), V3 = (x, y, z) => new THREE.Vector3(x, y, z);
const LOCK = 0.45, BW = 3.6, BH = 1.2, BB = 0.8, SKIN = 0xf2c6a4;                 // ロッカーの奥行、黒板の幅・高さ・下のはしの高さ
export const HB = 1.40;                                                          // 子どもの形は身長1.40mで作ってある

let _sky; function skyTex() { return _sky ||= tex(canvas(256, 256, (g, w, h) => { const q = g.createLinearGradient(0, 0, 0, h); q.addColorStop(0, '#a9d3f3'); q.addColorStop(0.62, '#e6f3fb'); q.addColorStop(0.63, '#b9cf9f'); q.addColorStop(1, '#8fb17c'); g.fillStyle = q; g.fillRect(0, 0, w, h); for (let i = 0; i < 16; i++) { g.fillStyle = `rgba(255,255,255,${0.25 + rnd() * 0.3})`; g.beginPath(); g.ellipse(rnd() * w, 30 + rnd() * 90, 18 + rnd() * 34, 6 + rnd() * 9, 0, 0, 7); g.fill(); } for (let i = 0; i < 12; i++) { g.fillStyle = ['#6f9a63', '#7fa96f', '#5f8a58'][i % 3]; g.beginPath(); g.arc(i * 24, 172 + rnd() * 10, 16 + rnd() * 12, 0, 7); g.fill(); } })); }
let _ck; function clockTex() { return _ck ||= tex(canvas(256, 256, (g, w) => { g.fillStyle = '#fbfaf6'; g.fillRect(0, 0, w, w); g.translate(128, 128); g.fillStyle = '#222'; g.font = '700 30px sans-serif'; g.textAlign = 'center'; g.textBaseline = 'middle'; for (let i = 1; i <= 12; i++) { const a = i * PI / 6; g.fillText(i, Math.sin(a) * 96, -Math.cos(a) * 96); } g.lineCap = 'round'; const hd = (a, l, t) => { g.lineWidth = t; g.beginPath(); g.moveTo(0, 0); g.lineTo(Math.sin(a) * l, -Math.cos(a) * l); g.stroke(); }; hd((10 + 10 / 60) * PI / 6, 54, 9); hd(10 * PI / 30, 82, 6); })); }
const _wk = {}; function worksTex(k) { return _wk[k] ||= tex(canvas(1024, 256, (g, w, h) => {
  g.fillStyle = k === 'art' ? '#cfe0d2' : '#d9c7a4'; g.fillRect(0, 0, w, h); const pal = ['#ef8d6b', '#f4c55a', '#6fb1a8', '#6a8fc7', '#d987a6', '#9bbf6a'];
  if (k === 'art') for (let r = 0; r < 2; r++) for (let c = 0; c < 14; c++) { const x = 14 + c * 72, y = 12 + r * 122; g.fillStyle = '#fffdf6'; g.fillRect(x, y, 60, 106); g.fillStyle = pal[rnd() * 6 | 0]; g.globalAlpha = 0.85; g.beginPath(); g.arc(x + 18 + rnd() * 24, y + 30 + rnd() * 20, 9 + rnd() * 11, 0, 7); g.fill(); g.fillStyle = pal[rnd() * 6 | 0]; g.fillRect(x + 5, y + 66, 50, 22 + rnd() * 12); g.globalAlpha = 1; }
  else for (let i = 0; i < 9; i++) { const x = 20 + i * 112, hh = 120 + rnd() * 80; g.fillStyle = ['#fffdf6', '#eaf4fb', '#fdf1dc'][i % 3]; g.fillRect(x, 24, 92, hh); g.fillStyle = pal[i % 6]; g.fillRect(x + 8, 34, 76, 16); g.fillStyle = 'rgba(60,60,60,.35)'; for (let y = 62; y < 24 + hh - 10; y += 14) g.fillRect(x + 8, y, 40 + rnd() * 34, 4); } })); }

export function classroom(v, { W = 8, D = 8 } = {}) {
  const { scene } = v, boardCv = canvas(2048, 683, () => {}), boardTex = tex(boardCv);
  const floorTex = tex(wood([214, 170, 116], 8, 1024, 1)), doorTex = tex(wood([206, 160, 108], 2, 512, 0.8)), lockTex = tex(wood([222, 186, 136], 3, 512, 0.7));
  const H = 3.0, room = new THREE.Group(), ceilG = new THREE.Group(); scene.add(room); room.add(ceilG);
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
  const zf = -D / 2; add(new THREE.PlaneGeometry(BW, BH), new THREE.MeshStandardMaterial({ map: boardTex, roughness: 0.92, envMapIntensity: 1.0 }), 0, BB + BH / 2, zf + 0.045);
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
  return { room, ceil: ceilG, boardCv, boardTex, W, D, H, zf, BW, BH, BB };
}

// 1人ずつの席（前から rows 段）
export function rows(n, { W = 8, D = 8, dw = 0.65, dd = 0.45, per = 7, front = 1.9 } = {}) {
  const R = Math.ceil(n / per), gx = (W - per * dw) / (per + 1), g = Math.min(0.65, (D - LOCK - 0.95 - front - R * dd) / Math.max(1, R - 1));
  return Array.from({ length: n }, (_, i) => { const r = Math.floor(i / per), c = i % per; return { x: -W / 2 + gx * (c + 1) + dw * (c + 0.5), z: -D / 2 + front + r * (dd + g) + dd / 2, ry: 0, row: r + 1, col: c + 1 }; });
}

export function seated(scene, seats, { Havg = 1.34, dw = 0.65, dd = 0.45, book = true } = {}) {
  const MAXN = seats.length;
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
  kids.forEach((k, i) => { const s = seats[i]; k.x = s.x; k.z = s.z; k.ry = s.ry; k.k = 1; k.pit = 0.05; });
  const topCol = kids.map(() => C3(WOODC)), topGoal = kids.map(() => C3(WOODC)), dh = 0.43 * Havg, bo = dd / 2 + 0.16;
  const _m = new THREE.Matrix4(), _q = new THREE.Quaternion(), _e = new THREE.Euler(), _p = V3(), _s = V3(), UPY = V3(0, 1, 0), qh = new THREE.Quaternion();
  const api = { I, kids, seats, dh, NECK, WOODC,
    top(i, c, now) { topGoal[i].set(c === null ? WOODC : c); if (now) topCol[i].copy(topGoal[i]); },
    head(i) { const k = kids[i], s = k.h * Havg / HB, f = [-Math.sin(k.ry), -Math.cos(k.ry)]; return V3(k.x - f[0] * bo, (NECK + 0.13) * s, k.z - f[1] * bo); },   // 頭のまん中
    place(t) {
      kids.forEach((k, i) => {
        const f = [-Math.sin(k.ry), -Math.cos(k.ry)], s = k.h * Havg / HB, px = k.x - f[0] * bo, pz = k.z - f[1] * bo, q = _q.setFromAxisAngle(UPY, k.ry);
        const set = (I0, x, y, z, sx, sy, sz, qq = q) => I0.setMatrixAt(i, _m.compose(_p.set(x, y, z), qq, _s.set(sx, sy, sz)));
        if (!api.fixed) {
          set(I.top, k.x, dh - 0.011, k.z, dw - 0.02, 0.022, dd - 0.02); set(I.frame, k.x, 0, k.z, dw, dh - 0.02, dd); set(I.blob, k.x - f[0] * 0.18, 0.004, k.z - f[1] * 0.18, dw + 0.45, 1, dd + 0.75); const b = book ? 1 : 0.0001; set(I.book, k.x - f[0] * 0.03, dh + 0.005, k.z - f[1] * 0.03, b, b, b);
          const cs = Havg / HB; set(I.chair, px - f[0] * 0.02, 0, pz - f[1] * 0.02, cs, cs, cs); set(I.legs, px, 0, pz, s, s, s); set(I.shirt, px, 0, pz, s, s, s); set(I.extra, px, 0, pz, s, s, s);
        }
        _e.set((k.pit || 0) + (k.nod || 0), k.ry + clamp(k.turn, -1.25, 1.25) + Math.sin(t * 0.7 + k.ph) * 0.035, 0, 'YXZ'); qh.setFromEuler(_e);
        set(I.head, px, NECK * s, pz, s, s, s, qh); const a = k.long ? 0.0001 : s, b = k.long ? s : 0.0001; set(I.hairA, px, NECK * s, pz, a, a, a, qh); set(I.hairB, px, NECK * s, pz, b, b, b, qh);
        topCol[i].lerp(topGoal[i], 0.14); I.top.setColorAt(i, topCol[i]);
      });
      if (!api.fixed) { for (const k in I) I[k].instanceMatrix.needsUpdate = true; api.fixed = true; } else for (const k of ['head', 'hairA', 'hairB']) I[k].instanceMatrix.needsUpdate = true;
      I.top.instanceColor.needsUpdate = true;
    },
  };
  return api;
}

const headShape = () => { const hd = ball(0.1, 30, 24), p = hd.attributes.position; for (let i = 0; i < p.count; i++) { const y = p.getY(i) / 0.1, k = y < 0 ? 1 - 0.18 * y * y : 1; p.setXYZ(i, p.getX(i) * 0.86 * k, p.getY(i) * 1.13, p.getZ(i) * 0.95 * k); } hd.computeVertexNormals(); return hd; };
export function teacherFig(scene) {
  const teacher = new THREE.Group(), tch = { g: teacher, H: 1.63, mouth: 1.51 }; scene.add(teacher); const hd = headShape();
  const eyeY = 0.142, headG = merge([[hd, SKIN, T(0, 0.13, 0)], ...[-1, 1].flatMap(s => [[ball(0.0098, 12, 10), 0x2a1d17, T(s * 0.031, eyeY, -0.0875, 0, 0, 0, 0.85, 1.25, 0.5)], [ball(0.018, 12, 8), SKIN, T(s * 0.086, 0.128, 0.004, 0, 0, 0, 0.55, 1.1, 0.8)], [ball(0.013, 12, 8), 0xf0a793, T(s * 0.047, 0.112, -0.0775, 0, s * -0.5, 0, 1, 0.65, 0.3)]]), [ball(0.008, 10, 8), 0xe9b592, T(0, 0.126, -0.096)], [tube([[-0.014, 0.100, -0.0865], [0, 0.0955, -0.0905], [0.014, 0.100, -0.0865]], 0.0024, 8, 6), 0xa9574a]]);
  const capHair = (ph, tilt, sx, sy, sz, dy) => { const g = new THREE.SphereGeometry(0.1, 30, 18, 0, PI * 2, 0, ph); g.applyMatrix4(T(0, 0.137 + dy, 0.006, tilt, 0, 0, sx, sy, sz)); return g; };
  const hairA = merge([[capHair(PI * 0.54, 0.50, 0.95, 1.18, 1.06, 0.002), 0xffffff], [tube([[-0.07, 0.200, -0.062], [-0.02, 0.196, -0.093], [0.035, 0.204, -0.088], [0.072, 0.200, -0.058]], 0.0165, 14, 8), 0xffffff]]);
  const blobT = tex(canvas(64, 64, g => { const q = g.createRadialGradient(32, 32, 2, 32, 32, 32); q.addColorStop(0, 'rgba(40,22,6,.55)'); q.addColorStop(0.55, 'rgba(40,22,6,.28)'); q.addColorStop(1, 'rgba(40,22,6,0)'); g.fillStyle = q; g.fillRect(0, 0, 64, 64); }));
  { const jk = 0x3d6b7d, sk = 0x3a3f49, m = VC({ roughness: 0.9 }), part = (g, x, y, z) => { const o = new THREE.Mesh(g, m); o.castShadow = true; o.position.set(x, y, z); teacher.add(o); return o; };
    const lt = new THREE.LatheGeometry([[0, 0.80], [0.15, 0.81], [0.165, 0.88], [0.142, 1.00], [0.160, 1.14], [0.178, 1.26], [0.165, 1.325], [0.12, 1.365], [0.055, 1.40], [0, 1.405]].map(p => new THREE.Vector2(...p)), 30); lt.applyMatrix4(T(0, 0, 0, 0, 0, 0, 1.05, 1, 0.66)); lt.computeVertexNormals();
    part(merge([[lt, jk], [new THREE.CylinderGeometry(0.045, 0.05, 0.1, 14), SKIN, T(0, 1.415, 0)], [bx(0.05, 0.20, 0.004), 0xf5f5ee, T(0, 1.27, -0.1155, -0.08)]]), 0, 0, 0);
    const leg = s => merge([[tube([[0, 0.02, 0], [s * 0.004, -0.38, -0.012], [0, -0.78, 0.006]], 0.064, 16, 12), sk], [ball(0.055), 0xf3f3f0, T(0, -0.815, -0.045, 0, 0, 0, 0.85, 0.7, 2.0)]]);
    tch.lL = part(leg(-1), -0.085, 0.86, 0); tch.lR = part(leg(1), 0.085, 0.86, 0);
    const arm = s => merge([[tube([[0, 0, 0], [s * 0.035, -0.26, 0.0], [s * 0.03, -0.50, -0.07]], 0.042, 16, 10), jk], [ball(0.052), jk], [ball(0.04), SKIN, T(s * 0.03, -0.54, -0.085, 0, 0, 0, 0.8, 1.2, 0.7)]]);
    tch.aL = part(arm(-1), -0.185, 1.315, 0); tch.aR = part(arm(1), 0.185, 1.315, 0);
    const h = part(headG.clone(), 0, 1.40, 0); h.scale.setScalar(1.06); tch.head = h; const hr = new THREE.Mesh(hairA, M(0x231813, { roughness: 0.55 })); hr.castShadow = true; h.add(hr);
    const b = new THREE.Mesh(new THREE.PlaneGeometry(0.8, 0.7), new THREE.MeshBasicMaterial({ map: blobT, transparent: true, depthWrite: false })); b.rotation.x = -PI / 2; b.position.y = 0.006; teacher.add(b); }
  return tch;
}
