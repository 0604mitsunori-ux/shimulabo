// 家事のねだん：主役の3D（①1日の家事を見る ②足もとのコインで分担をくらべる ③来てもらう）
// 時間・お金・予定・部屋のようすは index.html の window.KN が計算する。ここは絵だけ（1の長さ≒1m・人は大きめ）。外の画像は読まない。
import { THREE, createView } from '../../assets/three/sim3d.js';
import { lerp, clamp, sprite } from '../../assets/three/anim3d.js';

const KN = window.KN, $ = id => document.getElementById(id), REDUCE = KN.reduce, el = $('view3d'), narrow = matchMedia('(max-width:640px)').matches, PI = Math.PI;
const V3 = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), smooth = (a, b, x) => { const k = clamp((x - a) / (b - a)); return k * k * (3 - 2 * k); };
let seed = 11; const rnd = () => { seed = (seed * 16807) % 2147483647; return seed / 2147483647; };
const v = createView(el, { views: { a: { tgt: [0, 0, 1], dist: 26, th: .9, ph: .9 } }, bg: 0xcfe8f5, near: .3, far: 300, minDist: 4, maxDist: 60, shadows: true, fog: [34, 92] });
const { scene, renderer, camera, cam, goal } = v; renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = 1.1;
v.sun.shadow.normalBias = .03; v.sun.shadow.bias = -.0006; { const c = v.sun.shadow.camera; c.left = c.bottom = -12; c.right = c.top = 12; c.near = 1; c.far = 90; c.updateProjectionMatrix(); } v.sun.target.position.set(.4, 0, 1.6);
const lamp = new THREE.PointLight(0xffc98a, 0, 16, 1.6); lamp.position.set(-1.6, 3.6, .6); scene.add(lamp);

// ================= 共通の部品 =================
const X = (x = 0, y = 0, z = 0, rx = 0, ry = 0, rz = 0, sx = 1, sy = sx, sz = sx) => new THREE.Matrix4().compose(V3(x, y, z), new THREE.Quaternion().setFromEuler(new THREE.Euler(rx, ry, rz)), V3(sx, sy, sz));
function merge(parts) { let n = 0; const G = parts.map(([g, c, m]) => { g = g.index ? g.toNonIndexed() : g; if (m) g.applyMatrix4(m); n += g.attributes.position.count; return [g, new THREE.Color(c)]; }); const P = new Float32Array(n * 3), N = new Float32Array(n * 3), C = new Float32Array(n * 3); let k = 0; for (const [g, c] of G) { P.set(g.attributes.position.array, k * 3); N.set(g.attributes.normal.array, k * 3); for (let i = 0; i < g.attributes.position.count; i++) C.set([c.r, c.g, c.b], (k + i) * 3); k += g.attributes.position.count; } const o = new THREE.BufferGeometry(); o.setAttribute('position', new THREE.BufferAttribute(P, 3)); o.setAttribute('normal', new THREE.BufferAttribute(N, 3)); o.setAttribute('color', new THREE.BufferAttribute(C, 3)); return o; }
const cyl = (a, b, h, s = 12) => new THREE.CylinderGeometry(a, b, h, s), box = (a, b, c) => new THREE.BoxGeometry(a, b, c), cap = (r, l, s = 10) => new THREE.CapsuleGeometry(r, l, 3, s), sph = (r, s = 12) => new THREE.SphereGeometry(r, s, Math.round(s * .7));
const VC = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .74 }), M = (c, o = {}) => new THREE.MeshStandardMaterial({ color: c, roughness: .85, ...o });
const tex = (w, h, f, rx = 1, ry = 1) => { const c = document.createElement('canvas'); c.width = w; c.height = h; f(c.getContext('2d'), w, h); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(rx, ry); t.anisotropy = 4; return t; };
const mesh = (g, m, x = 0, y = 0, z = 0, p = scene) => { const a = new THREE.Mesh(g, m); a.position.set(x, y, z); a.castShadow = a.receiveShadow = true; p.add(a); return a; };

// ================= 外：芝生・道・木・近所の家 =================
{ const gt = tex(256, 256, (c, w) => { c.fillStyle = '#9fc37f'; c.fillRect(0, 0, w, w); for (let i = 0; i < 1500; i++) { c.fillStyle = i % 2 ? 'rgba(120,165,92,.5)' : 'rgba(186,214,146,.45)'; c.fillRect(rnd() * w, rnd() * w, 2, 5); } }, 26, 26); const g = new THREE.Mesh(new THREE.CircleGeometry(95, 40), M(0xffffff, { map: gt })); g.rotation.x = -PI / 2; g.position.y = -.06; g.receiveShadow = true; scene.add(g);
  const rd = new THREE.Mesh(new THREE.PlaneGeometry(190, 3.6), M(0x8f949a)); rd.rotation.x = -PI / 2; rd.position.set(0, -.045, 11.2); rd.receiveShadow = true; scene.add(rd); const P = []; for (let i = -14; i < 14; i++) P.push([box(1.5, .01, .1), 0xffffff, X(i * 3.4, -.035, 11.2)]); P.push([box(190, .08, .25), 0xc9ccca, X(0, -.02, 9.3)]);
  for (let i = 0; i < 6; i++) P.push([cyl(.36, .4, .06, 10), 0xd8d0c0, X(2.8 + Math.sin(i * 2) * .1, -.02, 4.9 + i * .72)]);   // げんかんの踏み石
  // 生け垣・ごみ置き場
  for (let i = 0; i < 9; i++) P.push([box(1.02, .62, .5), 0x6f9c52, X(-7.4, .28, -3.6 + i * 1.02, 0, PI / 2)]); for (let i = 0; i < 8; i++) P.push([box(1.0, .62, .5), 0x6f9c52, X(8.1, .28, -3.4 + i * 1.0, 0, PI / 2)]);
  P.push([box(1.5, .06, .8), 0x9aa3a8, X(4.9, .0, 8.4)], [box(1.5, .6, .06), 0x6d8f86, X(4.9, .3, 8.05)], [box(.06, .6, .75), 0x6d8f86, X(4.18, .3, 8.4)], [box(.06, .6, .75), 0x6d8f86, X(5.62, .3, 8.4)], [box(.12, .8, .12), 0x8c6a4a, X(3.62, .4, 7.9)], [box(.36, .26, .3), 0xc2503c, X(3.62, .92, 7.9)]);
  // 近所の家
  for (const [x, z, w, h, c, r] of [[-15, -13, 6, 3, 0xefe3cf, 0x7d8894], [-6, -16, 6.4, 3.6, 0xe4ddd2, 0xa8624c], [4, -15, 5.6, 3.1, 0xf1e8d8, 0x5f7a86], [13.5, -13, 6.4, 3.4, 0xe9dcc8, 0x94644d], [22, -9, 6, 3, 0xe6e0d6, 0x7a8790], [-23, -8, 6, 3.2, 0xefe3cf, 0x8d5c48], [17, 20, 6, 3, 0xeadfce, 0x6f8792], [-16, 20, 6, 3.2, 0xeee4d4, 0x9a6350]]) { P.push([box(w, h, 4.6), c, X(x, h / 2, z)]); const ro = new THREE.CylinderGeometry(.05, w * .78, 1.7, 4); ro.rotateY(PI / 4); P.push([ro, r, X(x, h + .85, z, 0, 0, 0, 1, 1, .85)], [box(1, .9, .1), 0x9fc4d6, X(x - w * .22, h * .55, z + 2.33)], [box(1, .9, .1), 0x9fc4d6, X(x + w * .22, h * .55, z + 2.33)]); }
  const m = new THREE.Mesh(merge(P), VC); m.receiveShadow = m.castShadow = true; scene.add(m);
  const TN = 26, a = new THREE.InstancedMesh(cyl(.13, .2, 1.8, 6), M(0x7c5b40), TN), b = new THREE.InstancedMesh(new THREE.IcosahedronGeometry(1, 1), M(0xffffff, { flatShading: true }), TN * 2), c = new THREE.Color(); const spots = [[7.4, -4.6], [-7.3, -5.4], [8.6, 5.6], [-8.6, 7.4]]; while (spots.length < TN) { const q = rnd() * 6.28, r = 17 + rnd() * 26, x = Math.cos(q) * r, z = Math.sin(q) * r; if (z > 0 && Math.abs(z - 11) < 4) continue; spots.push([x, z]); } spots.forEach(([x, z], i) => { const s = .8 + rnd() * .6; a.setMatrixAt(i, X(x, .9 * s, z, 0, 0, 0, s)); for (let j = 0; j < 2; j++) { b.setMatrixAt(i * 2 + j, X(x + (j ? .55 : -.2) * s, (2.4 + j * .5) * s, z + (j ? .3 : 0), rnd(), rnd() * 6, 0, s * (j ? .8 : 1.15))); b.setColorAt(i * 2 + j, c.set([0x79ab58, 0x8fb863, 0x669a4d][Math.floor(rnd() * 3)])); } }); a.castShadow = b.castShadow = true; scene.add(a, b); }

// ================= 家：床・かべ・家具（屋根はない） =================
const home = new THREE.Group(); scene.add(home);
const RM = { kitchen: [-6, -1.6, -4.2, -1], wc: [-1.6, .9, -4.2, -1], bath: [.9, 2.9, -4.2, -1], kids: [2.9, 6, -4.2, -1], living: [-6, 1.9, -1, 4.2], hall: [1.9, 3.7, -1, 4.2] };
{ const wood = tex(256, 256, (c, w) => { for (let y = 0; y < 8; y++) { c.fillStyle = ['#d9ae7c', '#d2a472', '#deb585', '#cf9f6b'][y % 4]; c.fillRect(0, y * 32, w, 32); c.fillStyle = 'rgba(120,80,45,.35)'; c.fillRect(0, y * 32, w, 1.6); c.fillRect((y * 97) % w, y * 32, 1.6, 32); } }, 2.4, 1.8);
  const tile = (a, b) => tex(128, 128, (c, w) => { c.fillStyle = a; c.fillRect(0, 0, w, w); c.strokeStyle = b; c.lineWidth = 3; for (let i = 0; i <= 2; i++) { c.beginPath(); c.moveTo(i * 64, 0); c.lineTo(i * 64, w); c.moveTo(0, i * 64); c.lineTo(w, i * 64); c.stroke(); } }, 3, 2.4);
  const FM = { kitchen: tile('#f3e3c6', '#dcc7a0'), wc: tile('#dcebf0', '#b8d3dd'), bath: tile('#bfe0e6', '#8fc3cf'), kids: tex(64, 64, (c, w) => { c.fillStyle = '#cfe0b0'; c.fillRect(0, 0, w, w); for (let i = 0; i < 90; i++) { c.fillStyle = 'rgba(255,255,255,.35)'; c.fillRect(rnd() * w, rnd() * w, 3, 3); } }, 3, 3), living: wood, hall: tile('#d8cdbf', '#bdae9b') };
  for (const k in RM) { const [a, b, c, d] = RM[k], m = new THREE.Mesh(new THREE.PlaneGeometry(b - a, d - c), M(0xffffff, { map: FM[k], roughness: .7 })); m.rotation.x = -PI / 2; m.position.set((a + b) / 2, .012, (c + d) / 2); m.receiveShadow = true; home.add(m); }
  const P = [], W = 0xf6eddc, T = 0xd8c3a0, wl = (x0, z0, x1, z1, h, t = .14, c = W) => { const lx = Math.abs(x1 - x0) + t, lz = Math.abs(z1 - z0) + t; P.push([box(lx, h, lz), c, X((x0 + x1) / 2, h / 2, (z0 + z1) / 2)], [box(lx + .04, .06, lz + .04), T, X((x0 + x1) / 2, h + .03, (z0 + z1) / 2)]); };
  P.push([box(12.5, .3, 5.7), 0xb9ac98, X(0, -.15, -1.25)], [box(10.1, .3, 5.4), 0xb9ac98, X(-1.15, -.151, 1.6)]);
  wl(-6, -4.2, 6, -4.2, 2.15); wl(-6, -4.2, -6, 4.2, 1.5); wl(6, -4.2, 6, -1, .75); wl(-6, 4.2, 2.3, 4.2, .3); wl(3.3, 4.2, 3.7, 4.2, .3); wl(3.7, -1, 3.7, 4.2, .5);
  wl(-1.6, -4.2, -1.6, -1, 1.0); wl(.9, -4.2, .9, -2.95, 1.0); wl(.9, -1.95, .9, -1, .8); wl(2.9, -4.2, 2.9, -1, 1.0); wl(-1.6, -1, -.98, -1, .62); wl(-.02, -1, 2.95, -1, .62); wl(3.75, -1, 6, -1, .62); wl(1.9, -1, 1.9, .75, .62); wl(1.9, 1.75, 1.9, 4.2, .62);
  // まど（光る）
  const win = []; for (const [x, w] of [[-4.2, 1.5], [-.4, .8], [1.9, .8], [4.5, 1.3]]) { P.push([box(w + .16, .86, .1), 0xffffff, X(x, 1.52, -4.12)]); win.push([box(w, .7, .12), 0xffffff, X(x, 1.52, -4.1)]); P.push([box(.04, .7, .14), 0xffffff, X(x, 1.52, -4.09)]); } for (const z of [1.2, 2.9]) { P.push([box(.1, .7, 1.16), 0xffffff, X(-5.92, .98, z)]); win.push([box(.12, .55, 1), 0xffffff, X(-5.9, .98, z)]); }
  v.win = new THREE.MeshStandardMaterial({ color: 0xbfe6f5, roughness: .2, emissive: 0xffe2a8, emissiveIntensity: 0 }); home.add(new THREE.Mesh(merge(win), v.win));
  // 台所
  P.push([box(3.6, .82, .62), 0xc98d5a, X(-4.1, .41, -3.8)], [box(3.7, .07, .68), 0xf4f1ea, X(-4.1, .86, -3.78)], [box(.72, .02, .5), 0x2c2f33, X(-4.9, .91, -3.78)], [cyl(.15, .15, .03, 16), 0x55595e, X(-5.08, .925, -3.78)], [cyl(.15, .15, .03, 16), 0x55595e, X(-4.72, .925, -3.78)], [box(.7, .03, .44), 0x9fb0b8, X(-3.5, .9, -3.78)], [cyl(.025, .025, .3, 8), 0xb8c2c8, X(-3.5, 1.04, -4.02)], [box(.04, .04, .22), 0xb8c2c8, X(-3.5, 1.19, -3.93)], [box(1.0, .3, .5), 0xd8dde0, X(-4.9, 1.9, -3.92)], [box(.78, 1.65, .66), 0xe7ecee, X(-2.08, .83, -3.8)], [box(.8, .02, .68), 0xb6c0c5, X(-2.08, 1.08, -3.79)], [box(.03, .3, .04), 0x9aa6ac, X(-2.38, 1.28, -3.45)], [box(1.4, .5, .34), 0xd9a878, X(-3.3, 1.75, -4.02)]);
  P.push([box(2.7, .84, .46), 0xdab98f, X(-4.4, .42, -1.05)], [box(2.84, .07, .56), 0xf8f3e8, X(-4.4, .87, -1.05)]);
  for (const x of [-1.05, .02]) P.push([box(.1, .3, .04), 0xffffff, X(-4.4 + x, .5, -3.47)]);
  // 洗面・トイレ・洗たく機
  P.push([box(.7, .92, .66), 0xf5f7f8, X(.36, .46, -3.78)], [cyl(.24, .24, .03, 20), 0x7fa7b8, X(.36, .5, -3.44, PI / 2)], [cyl(.17, .17, .04, 20), 0x33444c, X(.36, .5, -3.43, PI / 2)], [box(.62, .1, .05), 0xd5dde0, X(.36, .84, -3.44)], [box(.85, .74, .5), 0xffffff, X(-1.02, .37, -3.86)], [cyl(.24, .18, .1, 18), 0xe6f1f5, X(-1.02, .79, -3.84)], [box(.7, .8, .04), 0xbfe0ea, X(-1.02, 1.5, -4.08)]);
  P.push([cyl(.2, .15, .36, 16), 0xffffff, X(.42, .18, -1.55)], [cyl(.25, .22, .08, 18), 0xffffff, X(.38, .4, -1.55)], [box(.2, .5, .46), 0xffffff, X(.72, .5, -1.55)]);
  // お風呂
  P.push([box(1.02, .56, 2.2), 0xf7fbfc, X(2.3, .28, -3.0)], [box(.78, .06, 1.92), 0x7fcbe0, X(2.3, .54, -3.0)], [cyl(.02, .02, 1.1, 8), 0xb8c2c8, X(1.15, 1.2, -4.0)], [cyl(.1, .06, .08, 12), 0xb8c2c8, X(1.15, 1.76, -3.92, .5)], [cyl(.16, .13, .22, 14), 0xf0c66a, X(1.3, .11, -3.7)]);
  // 子ども部屋・ねる部屋
  P.push([box(1.15, .26, 2.0), 0xa77c55, X(5.3, .2, -3.1)], [box(1.1, .2, 1.94), 0xfaf8f2, X(5.3, .42, -3.1)], [box(.7, .14, .4), 0xffffff, X(5.3, .56, -3.8)], [box(1.16, .13, 1.25), 0x6fa8cf, X(5.3, .55, -2.75)], [box(1.2, .75, .1), 0xa77c55, X(5.3, .42, -4.08)], [box(.95, .5, .45), 0xe8a24a, X(3.6, .25, -3.88)], [box(.95, .8, .3), 0xf2dcb8, X(4.42, .4, -4.0)]); for (let i = 0; i < 6; i++) P.push([box(.09, .34, .2), [0xd9574a, 0x3f8fd0, 0xf0b63a, 0x58a56a, 0x8c6fc0, 0xe77f3a][i], X(4.12 + i * .11, .97, -4.0)]); P.push([cyl(.85, .85, .03, 28), 0xf3c9c0, X(4.1, .03, -1.95)]);
  // 居間：テーブル・いす・ソファ・ローテーブル・ラグ・本だな
  P.push([box(1.9, .08, 1.05), 0xb9834f, X(-4.3, .74, 1.2)]); for (const x of [-5.1, -3.5]) for (const z of [.8, 1.6]) P.push([cyl(.04, .035, .7, 8), 0x8c6038, X(x, .35, z)]); for (const [x, z, r] of [[-4.8, .35, 0], [-3.8, .35, 0], [-4.8, 2.05, PI], [-3.4, 2.05, PI]]) { P.push([box(.44, .06, .44), 0xe0b27c, X(x, .42, z)], [box(.44, .5, .06), 0xe0b27c, X(x, .7, z + (r ? .2 : -.2))]); for (const a of [-.17, .17]) for (const b of [-.17, .17]) P.push([cyl(.025, .025, .42, 6), 0x9a6d42, X(x + a, .21, z + b)]); }
  P.push([box(2.7, .34, .85), 0x5f8f8a, X(-1.7, .25, 3.62)], [box(2.7, .5, .24), 0x568480, X(-1.7, .6, 3.98)], [box(.24, .5, .85), 0x568480, X(-3.12, .4, 3.62)], [box(.24, .5, .85), 0x568480, X(-.28, .4, 3.62)], [box(.42, .34, .16), 0xf0c56a, X(-2.75, .6, 3.72, -.3, .2)], [box(1.3, .06, .62), 0xc79a63, X(-1.7, .4, 2.0)]); for (const x of [-2.2, -1.2]) for (const z of [1.8, 2.2]) P.push([cyl(.03, .03, .38, 6), 0x8c6038, X(x, .2, z)]);
  P.push([cyl(1.15, 1.15, .035, 36), 0xf2d9a6, X(.75, .03, 2.7)], [cyl(.9, .9, .04, 36), 0xf8ecd0, X(.75, .032, 2.7)], [box(.36, 1.2, 1.5), 0xb9834f, X(-5.7, .6, -.05)]); for (let i = 0; i < 16; i++) P.push([box(.2, .26 + rnd() * .08, .075), [0xd9574a, 0x4a86b8, 0xe7b04a, 0x6f9f6a, 0x9a7bb8, 0xeee3d0][i % 6], X(-5.56, .42 + (i > 7 ? .5 : 0), -.65 + (i % 8) * .16)]);
  P.push([cyl(.2, .15, .34, 14), 0xf0ede6, X(1.4, .17, -.55)]); for (let i = 0; i < 7; i++) P.push([sph(.2, 8), i % 2 ? 0x5f9a56 : 0x78b066, X(1.4 + Math.cos(i * 2.4) * .17, .55 + i * .08, -.55 + Math.sin(i * 2.4) * .17, 0, 0, 0, 1, .7, 1)]);
  // げんかん・物ほし
  P.push([box(.36, .8, 1.3), 0xc79a63, X(3.45, .4, .2)], [box(1.0, .03, .6), 0x8b5a3c, X(2.8, .03, 3.75)], [box(.09, 1.75, .09), 0x8c6038, X(2.33, .87, 4.2)], [box(.09, 1.75, .09), 0x8c6038, X(3.27, .87, 4.2)], [box(1.03, .09, .09), 0x8c6038, X(2.8, 1.78, 4.2)], [box(.8, 1.62, .06), 0xb5683c, X(2.42, .82, 3.78, 0, -PI / 2 + .1)]);
  for (const x of [4.4, 7.1]) P.push([cyl(.045, .055, 1.9, 8), 0xaab4ba, X(x, .95, 1.4)], [cyl(.24, .28, .12, 14), 0xc9c4b8, X(x, .02, 1.4)]); P.push([cyl(.03, .03, 2.8, 8), 0xd9e0e4, X(5.75, 1.86, 1.4, 0, 0, PI / 2)]);
  for (let i = 0; i < 9; i++) { const x = 6.2 + (i % 5) * .32, z = 4.0 + Math.floor(i / 5) * .4; P.push([sph(.17, 8), 0x6da155, X(x, .12, z)], [sph(.08, 7), [0xe8637a, 0xf4c13d, 0xffffff, 0xd66fb0][i % 4], X(x + .02, .3, z)]); }
  const m = new THREE.Mesh(merge(P), VC); m.castShadow = m.receiveShadow = true; home.add(m); }

// ================= たまるもの・片づくもの（数字 0〜1 で出たり消えたりする） =================
const K = {}; const pile = (k, n, f) => { K[k] = []; for (let i = 0; i < n; i++) { const m = f(i); m.castShadow = true; m.userData.o = m.scale.clone(); scene.add(m); K[k].push(m); } };
const mm = (g, c, x, y, z, rx = 0, ry = 0, rz = 0, s = [1, 1, 1], o) => { const m = new THREE.Mesh(g, M(c, o)); m.position.set(x, y, z); m.rotation.set(rx, ry, rz); m.scale.set(...s); return m; };
const CL = [0xe06a5a, 0x4a90c8, 0xf0be52, 0x6fb07a, 0x9a7cc8, 0xf4f1ea, 0xe88f4a], plate = cyl(.17, .12, .035, 18), cloth = (() => { const s = new THREE.Shape(); [[-.16, 0], [.16, 0], [.16, .34], [.29, .24], [.35, .36], [.15, .5], [-.15, .5], [-.35, .36], [-.29, .24], [-.16, .34]].forEach((p, i) => i ? s.lineTo(...p) : s.moveTo(...p)); return new THREE.ExtrudeGeometry(s, { depth: .04, bevelEnabled: false }); })();
pile('dish', 9, i => mm(plate, [0xffffff, 0xe9f2f7, 0xf7e2c8][i % 3], -3.5 + [0, .36, -.36][i % 3], .93 + Math.floor(i / 3) * .045, -3.7 + (i % 3) * .05, .05 * (i % 2), i, .06));
pile('lint', 9, i => mm(sph(.2, 9), CL[i % 7], -.55 + (i % 3) * .3, .09 + Math.floor(i / 4) * .13, -3.15 + Math.floor(i / 3) * .28 + (i % 2) * .08, i, i * 2, 0, [1.25, .5, .9]));
pile('line', 8, i => mm(cloth, CL[(i + 2) % 7], 4.72 + i * .3, 1.3, 1.4, 0, .12 * (i % 2 ? 1 : -1), 0, [1.15, 1.1, 1]));
pile('fold', 6, i => mm(box(.34, .07, .26), CL[(i + 2) % 7], -2.05 + (i % 2) * .42, .47 + Math.floor(i / 2) * .075, 2.0, 0, .04 * i));
pile('dust', 11, i => { const a = [[-.6, .2], [.9, .4], [-2.6, 2.6], [-.2, 1.3], [-2.9, .0], [.2, 3.6], [-1.6, 1.1], [1.2, 1.4], [-5.2, 3.2], [-3.4, 3.3], [-.9, -.4]][i]; return i % 3 === 0 ? mm(box(.36, .05, .27), CL[i % 7], a[0], .05, a[1], 0, i * 1.3) : i % 3 === 1 ? mm(sph(.17, 8), CL[(i + 3) % 7], a[0], .07, a[1], 0, i, 0, [1.4, .4, 1]) : mm(new THREE.IcosahedronGeometry(.11, 0), 0xf5f2ea, a[0], .09, a[1], i, i); });
pile('toy', 10, i => { const a = [[3.5, -2.9], [4.3, -2.6], [3.4, -1.8], [4.7, -1.5], [4.0, -1.4], [3.9, -3.2], [1.1, 2.3], [.3, 3.1], [1.4, 3.1], [.6, 2.1]][i], c = [0xe5533f, 0x3f86c9, 0xf3bf3c, 0x57a968][i % 4]; return i % 3 === 2 ? mm(sph(.13, 12), c, a[0], .15, a[1]) : mm(box(.2, .2, .2), c, a[0], .12, a[1], 0, i * .9); });
pile('grime', 7, i => { const m = mm(new THREE.CircleGeometry(.2 + (i % 3) * .06, 12), 0x6f7a58, 1.2 + (i % 2) * .38, .022, -3.5 + i * .34, -PI / 2, 0, i, [1, .8, 1], { transparent: true, opacity: .55, depthWrite: false }); return m; });
pile('wc', 6, i => mm(new THREE.CircleGeometry(.17 + (i % 2) * .06, 12), 0x8a7f66, -1.2 + (i % 3) * .5, .022, -2.3 + Math.floor(i / 3) * .75, -PI / 2, 0, i, [1, .8, 1], { transparent: true, opacity: .5, depthWrite: false }));
const bagG = merge([[sph(.26, 12), 0x7fa38f, X(0, .24, 0, 0, 0, 0, 1, 1.05, .95)], [cyl(.03, .1, .16, 8), 0x7fa38f, X(0, .56, 0)]]), bagM = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .4 }); const bag = (x, z, s = 1) => { const m = new THREE.Mesh(bagG, bagM); m.position.set(x, .02, z); m.scale.setScalar(s); return m; };
pile('trash', 3, i => bag(2.25 + i * .5, 2.9 - (i % 2) * .25, .95)); pile('binb', 3, i => bag(4.5 + i * .42, 8.4, .95));
pile('leaf', 14, i => mm(new THREE.CircleGeometry(.12, 5), [0xc77b32, 0xd9a13c, 0xa65a2c][i % 3], 4.5 + (i * .73) % 2.7, -.03, 2.7 + (i * 1.37) % 2.3, -PI / 2, 0, i, [1, .7, 1], { side: THREE.DoubleSide }));
const bowlG = merge([[cyl(.15, .08, .1, 16), 0xffffff, X(0, .05, 0)], [sph(.13, 12), 0xffffff, X(0, .1, 0, 0, 0, 0, 1, .5, 1)]]), dishG = merge([[cyl(.2, .15, .03, 18), 0xf4e6d0, X(0, .02, 0)], [sph(.12, 10), 0xc9753a, X(-.03, .05, 0, 0, 0, 0, 1.1, .45, .8)], [sph(.07, 8), 0x6fae4f, X(.11, .05, .03, 0, 0, 0, 1, .7, 1)]]);
pile('food', 8, i => { const m = new THREE.Mesh(i % 2 ? dishG : bowlG, VC); m.position.set(-4.85 + Math.floor(i / 4) * 1.1 + (i % 2) * .34, .79, i % 4 < 2 ? .95 : 1.45); return m; });
const gro = merge([[box(.34, .4, .22), 0xefe2c6, X(0, .2, 0)], [cyl(.05, .05, .3, 8), 0x6fae4f, X(-.08, .45, 0, 0, 0, .2)], [sph(.08, 8), 0xe0503c, X(.08, .42, .02)], [cyl(.045, .045, .3, 8), 0xe5b36a, X(.02, .48, -.05, .2)]]); pile('bag', 2, i => { const m = new THREE.Mesh(gro, VC); m.position.set(-4.9 + i * .5, .9, -1.05); return m; });
function setK(o, dt) { for (const k in K) { const n = K[k].length, x = (o[k] || 0) * n; K[k].forEach((m, i) => { const g = clamp(x - i + (x > 0 ? .0 : 0)), c = m.userData.s === undefined ? g : m.userData.s + (g - m.userData.s) * Math.min(1, dt * 9); m.userData.s = c; const q = c < .02 ? 0 : c; m.visible = q > 0; if (q) m.scale.copy(m.userData.o).multiplyScalar(.35 + .65 * q); }); } }

// ================= 人（関節：もも・ひざ・肩・ひじ・上体・頭） =================
const HIP = .9, L1 = .43, L2 = .47, A1 = .27, A2 = .28, SH = .45, SW = .2;
function doll({ shirt, pants = 0x44505c, apron = null, hair = 0x3a2a20, skin = 0xf0c6a0, size = 1.42, child = false, long = false }) {
  const g = new THREE.Group(), hip = new THREE.Group(), up = new THREE.Group(), D = (p, par) => { const m = new THREE.Mesh(merge(p), VC); m.castShadow = true; par.add(m); return m; }; g.add(hip); hip.add(up); const hs = child ? 1.75 : 1.28;
  const B = [[cap(.15, .2, 12), shirt, X(0, .29, 0, 0, 0, 0, 1.12, 1, .76)], [cap(.075, .24, 8), shirt, X(0, SH - .02, 0, 0, 0, PI / 2)], [cap(.142, .06, 12), pants, X(0, .05, 0, 0, 0, 0, 1.1, 1, .82)], [cyl(.05, .058, .12, 8), skin, X(0, SH + .08, .01)]]; if (apron) B.push([new THREE.CylinderGeometry(.176, .215, .52, 14, 1, true, -1.05, 2.1), apron, X(0, .1, .0, 0, 0, 0, 1, 1, .85)], [new THREE.CylinderGeometry(.168, .172, .22, 12, 1, true, -.6, 1.2), apron, X(0, .42, 0, 0, 0, 0, 1, 1, .82)], [box(.05, .05, .05), apron, X(0, .3, -.13)]); D(B, up);
  const hd = [[sph(.112, 16), skin, X(0, .1, 0, 0, 0, 0, .95, 1.06, .97)], [new THREE.SphereGeometry(.12, 16, 8, 0, PI * 2, 0, PI * .54), hair, X(0, .115, -.012, -.34, 0, 0, .97, 1.05, 1)], [sph(.024, 6), skin, X(.105, .085, 0)], [sph(.024, 6), skin, X(-.105, .085, 0)], [sph(.014, 6), 0x2a211c, X(.038, .1, .103)], [sph(.014, 6), 0x2a211c, X(-.038, .1, .103)], [sph(.016, 6), 0xf0a08a, X(.062, .062, .088)], [sph(.016, 6), 0xf0a08a, X(-.062, .062, .088)], [box(.04, .009, .01), 0xb5513f, X(0, .045, .106)]]; if (long) hd.push([sph(.07, 10), hair, X(0, .17, -.13)]);
  const head = new THREE.Group(); head.position.set(0, SH + .11, .012); up.add(head); const hm = D(hd, head); hm.scale.setScalar(hs);
  const leg = s => { const a = new THREE.Group(); a.position.set(s * .085, 0, 0); hip.add(a); D([[cap(.076, L1 - .12, 8), pants, X(0, -L1 / 2, 0)]], a); const b = new THREE.Group(); b.position.y = -L1; a.add(b); D([[cyl(.066, .05, L2 - .06, 8), pants, X(0, -(L2 - .1) / 2, 0)], [sph(.064, 8), pants], [cap(.05, .12, 7), 0xf6f2ea, X(0, -L2 + .045, .045, PI / 2)]], b); return { a, b }; };
  const arm = s => { const a = new THREE.Group(); a.position.set(s * SW, SH - .02, 0); up.add(a); D([[cap(.05, A1 - .06, 8), shirt, X(0, -A1 / 2, 0)], [sph(.06, 8), shirt]], a); const b = new THREE.Group(); b.position.y = -A1; a.add(b); D([[cyl(.042, .032, A2 - .06, 8), skin, X(0, -(A2 - .06) / 2, 0)], [sph(.046, 9), skin, X(0, -A2 + .03, 0)]], b); return { a, b }; };
  const r = { g, hip, up, head, lL: leg(1), lR: leg(-1), aL: arm(1), aR: arm(-1), S: size * (child ? .62 : 1), phi: rnd() * 6, q: [], pos: V3(2.8, 0, 3), node: 'h1', path: [], spot: '', ang: 0, vis: 1 }; g.scale.setScalar(r.S);
  // 手に持つ道具
  const pr = (k, parts, par, x, y, z, rx = 0) => { const m = D(parts, par); m.position.set(x, y, z); m.rotation.x = rx; m.visible = false; (r.pr = r.pr || {})[k] = m; }; const hY = -A2 + .02;
  if (!child) { pr('pan', [[cyl(.13, .11, .05, 16), 0x33383d, X(0, 0, .26)], [box(.03, .02, .2), 0x33383d, X(0, .01, .08)], [sph(.08, 8), 0xf0b23c, X(0, .03, .26, 0, 0, 0, 1, .4, 1)]], r.aL.b, 0, hY, .02, 1.6); pr('spat', [[box(.02, .02, .24), 0x8c6038, X(0, 0, .12)], [box(.06, .01, .08), 0x8c6038, X(0, 0, .27)]], r.aR.b, 0, hY, 0, 1.9); pr('cloth', [[box(.16, .03, .12), 0xf7d35c, X()]], r.aR.b, 0, hY - .03, .02); pr('towel', [[box(.3, .3, .03), 0x8fc4e0, X(0, -.1, .02)]], r.aR.b, 0, hY, .03, 1.9); pr('bagT', [[sph(.17, 10), 0x7fa38f, X(0, -.22, 0, 0, 0, 0, 1, 1.1, 1)], [cyl(.02, .06, .1, 6), 0x7fa38f, X(0, -.03, 0)]], r.aR.b, 0, hY, 0); pr('bagS', [[box(.24, .28, .13), 0xefe2c6, X(0, -.2, 0)], [cyl(.03, .03, .16, 6), 0x6fae4f, X(.05, -.02, 0)]], r.aL.b, 0, hY, 0); pr('pen', [[box(.012, .12, .012), 0x2b5fa8, X(0, .03, 0)]], r.aR.b, 0, hY, .03, 1.2);
    pr('vac', [[cyl(.018, .018, 1.0, 6), 0x9aa6ad, X(0, .52, .32, -.5)], [box(.3, .06, .13), 0xc2443a, X(0, .04, .58)], [cap(.07, .16, 8), 0xc2443a, X(0, .82, .16, -.5)]], g, -.2, 0, 0); pr('broom', [[cyl(.016, .016, 1.05, 6), 0x9a6d42, X(0, .6, .3, -.35)], [cyl(.05, .15, .26, 8), 0xd9b25a, X(0, .12, .47, -.35)]], g, -.16, 0, 0); }
  scene.add(g); return r;
}
const DL = { A: doll({ shirt: 0xd9692b, apron: 0xfff1d8, hair: 0x4a3123, long: true }), B: doll({ shirt: 0x2f8296, pants: 0x3a4656, apron: 0xf3e2c0, hair: 0x2b211c }), C: doll({ shirt: 0x8a9f3a, pants: 0x6a5a4a, apron: 0xf6ead4, hair: 0x9a948c }), K: doll({ shirt: 0xf0b428, pants: 0x4b6a9a, hair: 0x33251c, size: 1.5, child: true }), baby: doll({ shirt: 0xe57a9c, pants: 0xf2d0da, hair: 0x5a3c28, size: 1.3, child: true }), S: doll({ shirt: 0x3f9d63, pants: 0x35404a, apron: 0xe9f7ee, hair: 0x33261f, long: true }) };
Object.values(DL).forEach(r => { r.g.visible = false; });
// しせい：[上体の前かがみ, 上体のひねり, 腰の高さ, 左もも, 左ひざ, 右もも, 右ひざ, 左肩, 左ひじ, 左ひらき, 右肩, 右ひじ, 右ひらき, 頭]
const crouch = [.45, 0, .5, -1.25, 2.0, -.35, 1.6];
function target(act, t) {
  const s = Math.sin, w = t * 7;
  switch (act) {
    case 'cook': return [.12, 0, HIP, 0, 0, 0, 0, -.8 + s(w * .5) * .08, -.75, -.05, -.95 + s(w) * .16, -.7, .1 + s(w * 1.0 + 1) * .14, .3];
    case 'dish': return [.2, 0, HIP, 0, 0, 0, 0, -.85, -.8, -.12, -.85 + s(w * 1.3) * .2, -.85, .12 + s(w * 1.3) * .1, .32];
    case 'vac': return [.24, s(w * .5) * .1, HIP - .02, -.22, .2, .2, .1, -.15, -.35, .15, -.62 + s(w * .5) * .3, -.4, -.02, .2];
    case 'broom': return [.18, s(w * .6) * .22, HIP - .01, -.15, .1, .15, .1, -.55, -.7, -.2, -.6 + s(w * .6) * .25, -.55, .02, .2];
    case 'scrub': return [...crouch, -1.0, -.3, 0, -1.05 + s(w * 1.6) * .32, -.3, .1 * s(w * .8), .1];
    case 'tidy': return [.75 + s(w * .45) * .3, 0, .78, -.55, 1.0, -.1, .75, -.9 - s(w * .45) * .4, -.25, -.1, -.9 + s(w * .45) * .4, -.25, .1, .1];
    case 'hang': return [-.05, 0, HIP, 0, 0, 0, 0, -2.45 + s(w * .5) * .2, -.3, -.1, -2.35 - s(w * .5) * .2, -.3, .1, -.4];
    case 'fold': return [.3, 0, .66, -.95, 1.55, -.95, 1.55, -.8, -.75, -.25 + s(w * .5) * .3, -.8, -.75, .25 - s(w * .5) * .3, .3];
    case 'write': return [.28, 0, .5, -1.5, 1.5, -1.5, 1.5, -.75, -1.0, -.15, -.85, -.95, .05 + s(w * 1.2) * .1, .3];
    case 'care': return [.3, s(w * .25) * .1, .5, -1.25, 2.0, -.35, 1.6, -1.0 + s(w * .4) * .25, -.5, -.1, -1.0 - s(w * .4) * .25, -.5, .1, .05];
    case 'sit': return [.02, 0, .46, -1.5, 1.45, -1.5, 1.45, -.45, -.7, -.05, -.45, -.7, .05, .02 + s(t) * .04];
    case 'wave': return [0, 0, HIP, 0, 0, 0, 0, -.1, -.2, .12, -.2, -.35, -2.5 + s(w) * .3, -.1];
    case 'play': return [.05 + s(w * .5) * .12, s(w * .3) * .3, .42, -1.45, 1.3, -1.45, 1.3, -.9 + s(w * .7) * .5, -.4, 0, -.9 - s(w * .7) * .5, -.4, 0, 0];
    default: return [.02 + s(t * 1.6) * .01, 0, HIP, 0, 0, 0, 0, -.05, -.15, .12, -.05, -.15, -.12, s(t * .7) * .06];
  }
}
function apply(r, q, k) { for (let i = 0; i < 14; i++) r.q[i] = r.q[i] === undefined ? q[i] : r.q[i] + (q[i] - r.q[i]) * k; const a = r.q; r.up.rotation.x = a[0]; r.up.rotation.y = a[1]; r.hip.position.y = a[2]; r.lL.a.rotation.x = a[3]; r.lL.b.rotation.x = a[4]; r.lR.a.rotation.x = a[5]; r.lR.b.rotation.x = a[6]; r.aL.a.rotation.x = a[7]; r.aL.b.rotation.x = a[8]; r.aL.a.rotation.z = a[9]; r.aR.a.rotation.x = a[10]; r.aR.b.rotation.x = a[11]; r.aR.a.rotation.z = a[12]; r.head.rotation.x = a[13]; }
const PROP = { cook: ['pan', 'spat'], dish: ['cloth'], scrub: ['cloth'], hang: ['towel'], fold: ['towel'], carry: ['bagT'], out: ['bagS'], write: ['pen'], vac: ['vac'], broom: ['broom'] };
function props(r, list) { if (!r.pr) return; for (const k in r.pr) r.pr[k].visible = !!list && list.includes(k); }

// ================= 歩く道（部屋の入口を通る） =================
const ND = { k: [-4.2, -2.3], ka: [-2.15, -1.9], kb: [-2.15, -.4], w0: [-.5, -.45], w1: [-.5, -2.3], b1: [1.45, -2.45], lc: [-.7, .9], lt: [-2.75, 1.9], ls: [-1.0, 2.7], p: [.1, 2.4], h0: [1.9, 1.25], h1: [2.8, 1.25], kd: [3.35, -1], kr: [3.9, -2.2], fd: [2.8, 4.2], o1: [2.8, 5.3], g0: [4.6, 5.1], g1: [5.4, 3.1], o2: [2.9, 8.6], bn: [3.7, 8.9], rd: [12, 10.4] }, ED = {};
for (const e of 'k-ka ka-kb kb-w0 kb-lc kb-lt w0-lc w0-w1 w1-b1 lc-lt lc-ls lc-p ls-p ls-lt lc-h0 h0-h1 h1-kd kd-kr h1-fd fd-o1 o1-g0 g0-g1 o1-o2 o2-bn o2-rd'.split(' ')) { const [a, b] = e.split('-'), d = Math.hypot(ND[a][0] - ND[b][0], ND[a][1] - ND[b][1]); (ED[a] = ED[a] || []).push([b, d]); (ED[b] = ED[b] || []).push([a, d]); }
// 場所：[いちばん近い道, x, z, 向き, 2人目以降がならぶ向きx, z]
const SP = { stove: ['k', -4.9, -3.05, PI, .75, .1], sink: ['k', -3.5, -3.05, PI, .75, 0], washer: ['w1', .3, -2.95, PI, -.7, .2], wc: ['w1', -.35, -1.75, PI / 2, 0, -.7], tub: ['b1', 1.4, -2.9, PI / 2, 0, .75], vacL: ['lc', -.5, 1.0, -.5, .9, .5], kids: ['kr', 4.2, -2.3, PI, -.7, .5], bin: ['bn', 4.0, 9.0, 2.6, -.6, .1], desk: ['lt', -3.45, 1.95, PI, -1.3, 0], yard: ['g1', 5.5, 3.6, .5, .8, .5], line: ['g1', 5.5, 2.05, PI, .8, 0], fold: ['ls', -1.7, 2.75, PI, .8, 0], play: ['p', -.15, 2.6, PI / 2, .2, .85], kidA: ['kr', 3.75, -1.95, PI / 2, .2, -.8], kidB: ['kr', 4.35, -2.75, PI / 2, 0, .8], shop: ['rd', 13, 10.4, PI / 2, 0, 0], hall: ['h1', 2.75, 2.2, 0, 0, 0], rest: ['ls', -2.5, 3.42, PI, .8, 0], eat0: ['lt', -3.4, 2.02, PI, 0, 0], eat1: ['lt', -3.8, .38, 0, 0, 0], eat2: ['lt', -4.8, .38, 0, 0, 0], eat3: ['lt', -5.45, 1.2, PI / 2, 0, 0],
  bPlay: ['p', .85, 2.7, -PI / 2, 0, 0], bKid: ['kr', 4.55, -1.95, -PI / 2, 0, 0], bTab: ['lt', -4.8, 2.0, PI, 0, 0], bTub: ['b1', 1.95, -3.0, -PI / 2, 0, 0], bBed: ['kr', 5.3, -3.3, 0, 0, 0], bye: ['o1', 2.8, 5.6, .35, 0, 0] };
function route(a, b) { const D = { [a]: 0 }, P = {}, Q = [a], done = new Set(); while (Q.length) { Q.sort((x, y) => D[x] - D[y]); const n = Q.shift(); if (n === b) break; if (done.has(n)) continue; done.add(n); for (const [m, d] of ED[n]) if (D[m] === undefined || D[n] + d < D[m]) { D[m] = D[n] + d; P[m] = n; Q.push(m); } } const o = [b]; while (o[0] !== a) { const p = P[o[0]]; if (!p) break; o.unshift(p); } return o; }
function goTo(r, id, slot, snap) { const s = SP[id], key = id + slot; if (r.spot !== key) { r.spot = key; const f = { x: s[1] + s[4] * slot, z: s[2] + s[5] * slot, a: s[3] }; r.goal = f; r.path = route(r.node, s[0]).map(n => ({ x: ND[n][0], z: ND[n][1], n })); r.path.push(f); if (r.path.length > 2) { const a = r.path[0], b = r.path[1]; if (Math.hypot(r.pos.x - b.x, r.pos.z - b.z) < Math.hypot(a.x - b.x, a.z - b.z)) r.path.shift(); } } if (snap) { r.pos.set(r.goal.x, 0, r.goal.z); r.node = s[0]; r.path = []; r.ang = r.goal.a; } }
const near2 = (a, b) => { while (a - b > PI) a -= 2 * PI; while (a - b < -PI) a += 2 * PI; return a; };
function move(r, dt, sp) {   // 道にそって歩く。もどり値＝着いたか
  let L = sp * dt, mv = false; while (r.path.length && L > 0) { const p = r.path[0], dx = p.x - r.pos.x, dz = p.z - r.pos.z, d = Math.hypot(dx, dz); if (d > .02) { r.ang = near2(r.ang, Math.atan2(dx, dz)); r.ang += (Math.atan2(dx, dz) - r.ang) * Math.min(1, dt * 14); r.ang = near2(r.ang, 0); mv = true; } if (d <= L) { r.pos.x = p.x; r.pos.z = p.z; L -= d; if (p.n) r.node = p.n; r.path.shift(); } else { r.pos.x += dx / d * L; r.pos.z += dz / d * L; L = 0; } }
  if (!r.path.length && r.goal) { r.ang = near2(r.ang, r.goal.a); r.ang += (r.goal.a - r.ang) * Math.min(1, dt * 9); } return !r.path.length && !mv;
}
function walk(r, dt, k = 1) { r.phi += dt * 10.5 * k; const s = Math.sin(r.phi), c = Math.cos(r.phi), q = [.08, -.1 * s, HIP - .015 + Math.abs(c) * .02, -.6 * s, .25 + .55 * Math.max(0, c), .6 * s, .25 + .55 * Math.max(0, -c), .55 * s, -.45, .08, -.55 * s, -.45, -.08, 0]; apply(r, q, Math.min(1, dt * 16)); }
let clock = 0;
function live(r, spot, act, slot, dt, snap, o = {}) {   // 1人を動かす
  goTo(r, spot, slot, snap); const ok = move(r, dt, o.sp || 4.4); if (ok || snap) { const wob = act === 'vac' ? Math.sin(clock * 3.5) * .16 : 0; apply(r, target(act, clock + slot), snap ? 1 : Math.min(1, dt * 9)); r.g.position.set(r.pos.x + Math.sin(r.ang) * wob, o.y || 0, r.pos.z + Math.cos(r.ang) * wob); props(r, PROP[act]); }
  else { walk(r, dt); r.g.position.copy(r.pos); props(r, o.carry); }
  r.g.rotation.set(0, r.ang, 0); r.ok = ok || snap; r.g.visible = o.hide ? !(ok && spot === 'shop') : true; return r.ok;
}

// ================= コイン =================
const goldM = new THREE.MeshStandardMaterial({ color: 0xf2c14a, metalness: .35, roughness: .32, emissive: 0x5a3a00, emissiveIntensity: .35 }), CN = 640, coinG = new THREE.CylinderGeometry(.2, .2, .052, 16), coins = new THREE.InstancedMesh(coinG, goldM, CN); coins.castShadow = coins.receiveShadow = true; coins.frustumCulled = false; scene.add(coins);
const tray = new THREE.Group(); scene.add(tray); const TX = i => -5.5 + i * 1.36; KN.CH.forEach((c, i) => { mesh(box(1.24, .05, 2.6), M(c.c), TX(i), .035, 6.05, tray).castShadow = false; const t = tex(256, 150, (g, w, h) => { g.fillStyle = c.c; g.fillRect(0, 0, w, h); g.fillStyle = '#fff'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.font = `900 ${c.s.length > 3 ? 60 : 80}px "Hiragino Sans","Noto Sans JP","Yu Gothic UI",Meiryo,sans-serif`; g.fillText(c.s, w / 2, h / 2 + 4); }), m = new THREE.Mesh(new THREE.PlaneGeometry(1.2, .7), new THREE.MeshBasicMaterial({ map: t, toneMapped: false })); m.rotation.x = -PI / 2; m.position.set(TX(i), .067, 6.96); tray.add(m); }); mesh(box(8.4, .08, 2.84), M(0x9a6d42), TX(2.5), -.01, 6.05, tray);
const mt = new THREE.Matrix4(), qt = new THREE.Quaternion(), UP = V3(0, 1, 0);
function drawCoins(e) {   // 1まい＝100円。1山は10まい（多いときは高くする）
  const tot = KN.mins().map((m, i) => m * KN.wage(i) / 6000), H = 10 * Math.max(1, Math.ceil(Math.max(...tot) / 60)); let n = 0; const act = new Set(KN.ppl.map((p, i) => (KN.cur(KN.T, i) || { c: -1 }).c)); e.y.forEach((y, c) => { const k = y / 100; for (let i = 0; i < k && n < CN; i++) { const u = clamp(k - i), pl = Math.floor(i / H), x = TX(c) - .27 + (pl % 2) * .54, z = 5.1 + Math.floor(pl / 2) * .52, yy = .085 + (i % H) * .055 + (u < 1 && act.has(c) ? Math.pow(1 - u, 1.5) * 1.8 : 0); qt.setFromAxisAngle(UP, i * 1.7); mt.compose(V3(x + Math.sin(i * 7.3) * .012, yy, z + Math.cos(i * 5.1) * .012), qt, V3(1, 1, 1)); coins.setMatrixAt(n++, mt); } }); coins.count = n; coins.instanceMatrix.needsUpdate = true;
}
// 分担：足もとのコイン（1まい＝500円・家事ごとの色のふち）
const TW = 420, tower = new THREE.InstancedMesh(new THREE.CylinderGeometry(.62, .62, .15, 32), new THREE.MeshStandardMaterial({ roughness: .45, metalness: .12 }), TW), rim = new THREE.InstancedMesh(new THREE.CylinderGeometry(.47, .47, .158, 26), goldM, TW); tower.castShadow = rim.castShadow = tower.receiveShadow = rim.receiveShadow = true; tower.frustumCulled = rim.frustumCulled = false; tower.setColorAt(0, new THREE.Color()); scene.add(tower, rim);
const HC = .165, thH = {}; const TWX = i => { const n = KN.ppl.length; return -.4 + (i - (n - 1) / 2) * (n > 3 ? 2.0 : 2.5); };
function drawTowers(dt) {
  let n = 0; const c = new THREE.Color(); KN.ppl.forEach((p, i) => { const h = KN.yenOf(p) / 500, cur = thH[p.id] = (thH[p.id] ?? 0) + (h - (thH[p.id] ?? 0)) * Math.min(1, dt * 5); let ac = 0, ci = 0; const cum = p.m.map((x, j) => ac += x * KN.wage(j) / 30000); for (let j = 0; j < cur && n < TW; j++) { while (ci < 5 && cum[ci] < j + .5) ci++; const f = Math.min(1, cur - j); mt.makeScale(1, f, 1); mt.setPosition(TWX(i), .02 + (j + f / 2) * HC, 6.5); tower.setMatrixAt(n, mt); rim.setMatrixAt(n, mt); tower.setColorAt(n++, c.set(KN.CH[ci].c)); } });
  tower.count = rim.count = n; tower.instanceMatrix.needsUpdate = rim.instanceMatrix.needsUpdate = true; tower.instanceColor.needsUpdate = true;
}
// 来てもらう：曜日の板・終わった部屋の光
const DAYN = ['月', '火', '水', '木', '金', '土', '日'], cal = DAYN.map((d, i) => { const g = new THREE.Group(); g.position.set(-4.5 + i * .97, 0, 6.2); const m = mesh(box(.9, .8, .12), M(0xffffff), 0, .62, 0, g); mesh(cyl(.05, .05, .3, 8), M(0x8c6038), 0, .15, 0, g); const s = sprite(d, { size: .62, color: '#3b2a20' }); s.position.set(0, .64, .09); s.renderOrder = 3; g.add(s); g.rotation.x = -.18; scene.add(g); g.userData.m = m; return g; });
const glow = {}; for (const k in RM) { const [a, b, c, d] = RM[k], m = new THREE.Mesh(new THREE.PlaneGeometry(b - a - .2, d - c - .2), new THREE.MeshBasicMaterial({ color: 0x35c26f, transparent: true, opacity: 0, depthWrite: false })); m.rotation.x = -PI / 2; m.position.set((a + b) / 2, .045, (c + d) / 2); m.renderOrder = 2; scene.add(m); glow[k] = m; }
const VD = n => ({ 1: [2], 2: [1, 4], 3: [0, 2, 4], 4: [0, 1, 3, 4], 5: [0, 1, 2, 3, 4], 6: [0, 1, 2, 3, 4, 5], 7: [0, 1, 2, 3, 4, 5, 6] })[n];

// ================= 名札 =================
const L = (t, o) => v.label(t, [0, 0, 0], o), lD = { A: L('', { accent: true }), B: L('', { accent: true }), C: L(''), K: L(''), S: L('', { accent: true }) }, lR = { kitchen: L('台所'), wc: L('洗面・トイレ'), bath: L('お風呂'), kids: L('子ども部屋'), living: L('居間'), hall: L('げんかん'), yard: L('庭') }, lC = KN.CH.map(c => L(c.s)), lU = L('コイン1まい＝100円分');
Object.values(lR).forEach(l => l.el.classList.add('rm')); const PRI = [lD.S, lD.A, lD.B, lD.C, lD.K, lU, ...lC, ...Object.values(lR)], hudE = $('knHud'), goE = $('knGo'), zE = el.querySelector('.zoom'), SZ = new Map(), wv = V3();
function layout() {
  const w = el.clientWidth, h = el.clientHeight, bx = [[hudE.offsetLeft, hudE.offsetTop, hudE.offsetWidth, hudE.offsetHeight], [goE.offsetLeft - goE.offsetWidth / 2, goE.offsetTop, goE.offsetWidth, goE.offsetHeight], [zE.offsetLeft, zE.offsetTop, zE.offsetWidth, zE.offsetHeight]]; camera.updateMatrixWorld();
  for (const l of PRI) { if (!l.show) continue; wv.copy(l.p).project(camera); if (wv.z > 1 || Math.abs(wv.x) > .97 || Math.abs(wv.y) > .97) { l.show = false; continue; } const tx = l.el.textContent; let z = SZ.get(l.el); if (!z || z[2] !== tx) { l.el.style.display = ''; z = [l.el.offsetWidth, l.el.offsetHeight, tx]; SZ.set(l.el, z); } const x0 = (wv.x + 1) / 2 * w - z[0] / 2, y0 = (1 - wv.y) / 2 * h - z[1] * 1.1, x1 = clamp(x0, 6, w - z[0] - 6), xh = bx[0][0] + bx[0][2] + 6; let ok = false; for (const [o, m] of l.el.classList.contains('acc') && x1 < xh && xh + z[0] + 6 < w ? [[0, 0], [-1, 0], [1, 0], [0, 1], [1, 1], [-1, 1], [2, 0]] : [[0, 0], [-1, 0], [1, 0], [-2, 0], [2, 0]]) { const x = m ? xh : x1, y = y0 + o * (z[1] + 4); if (y < 4 || y + z[1] > h - 4) continue; if (bx.some(q => x < q[0] + q[2] + 4 && x + z[0] + 4 > q[0] && y < q[1] + q[3] + 3 && y + z[1] + 3 > q[1])) continue; bx.push([x, y, z[0], z[1]]); l.el.style.marginLeft = (x - x0).toFixed(1) + 'px'; l.el.style.marginTop = (y - y0).toFixed(1) + 'px'; ok = true; break; } if (!ok) l.show = false; }
}
const roomL = (k, t) => { const r = RM[k], l = lR[k]; l.show = true; l.set(t); if (r) l.at((r[0] + r[1]) / 2, k === 'living' || k === 'hall' ? .1 : 1.0, k === 'living' ? 0 : k === 'hall' ? 3.2 : r[2] + .5); else l.at(5.6, .1, 4.4); };

// ================= 時刻で変わる光 =================
const SK = [[5.5, 0xf4c9a8, .95, 1.5, 0xffc08a, 0], [7, 0xf7dcc0, 1.25, 2.1, 0xffdcb0, 0], [9, 0xcfe8f5, 1.55, 2.6, 0xfff3de, 0], [15.5, 0xcfe8f5, 1.55, 2.6, 0xfff0d6, 0], [17.4, 0xf6be92, 1.2, 2.1, 0xffb877, .25], [18.8, 0x6d74a0, .95, .7, 0xb9b6ff, .8], [20, 0x35426e, .8, .42, 0x9fb2ff, 1], [24, 0x263259, .74, .38, 0x9fb2ff, 1]], c1 = new THREE.Color(), c2 = new THREE.Color();
function sky(T) { let i = 0; while (i < SK.length - 2 && SK[i + 1][0] < T) i++; const a = SK[i], b = SK[i + 1], k = clamp((T - a[0]) / (b[0] - a[0])); scene.background.copy(c1.set(a[1]).lerp(c2.set(b[1]), k)); scene.fog.color.copy(scene.background); v.hemi.intensity = lerp(a[2], b[2], k); v.sun.intensity = lerp(a[3], b[3], k); v.sun.color.copy(c1.set(a[4]).lerp(c2.set(b[4]), k)); const n = lerp(a[5], b[5], k); lamp.intensity = n * 34; v.win.emissiveIntensity = n * .9; const q = clamp((T - 5) / 14) * PI, x = Math.cos(q) * 26; v.sun.position.set(x + .4, 13 + Math.sin(q) * 24, 21); }
v.hemi.groundColor.set(0xc9b594);

// ================= カメラ =================
const C = { x: 0, y: 0, z: 1.4, th: .9, ph: .95, d: 25 }; let offTh = 0, offPh = 0, zoomK = 1, setD = 26, key = '', intro = REDUCE ? 1 : 0;
function camera2(dt, t, fx, fz) {
  const tab = KN.tab, mode = KN.cam; let x = .4, y = 0, z = 1.6, th = .34, ph = .74, d = narrow ? 14.6 : 15.6;
  if (tab === 0) { if (mode === 'auto') { const k = narrow ? .74 : .42; x = lerp(-.4, fx, k); z = lerp(3.0, fz - .7, k); d = narrow ? 11 : 14.4; } else { z = narrow ? 1.5 : 2.4; d = narrow ? 16.4 : 17; } }
  if (tab === 1) { const n = KN.ppl.length, mh = Math.max(...KN.ppl.map(p => KN.yenOf(p) / 500 * HC)); if (mode !== 'all') { x = narrow ? 0 : -.4; z = 6.2; y = Math.min(6, mh * .5 + (narrow ? 2.0 : 1.2)); th = .2; ph = .2; d = Math.max(narrow ? 6.6 : 8.4, (mh + 3.4) * (narrow ? 1.25 : 1.75), n * 2.3 + (narrow ? 1.6 : 3)); } else { y = 1; z = 3; d = 18; } }
  if (tab === 2) { z = narrow ? .4 : mode === 'all' ? 2.6 : 1.7; d = narrow ? 14.8 : mode === 'all' ? 17 : 15.2; x = narrow ? -.3 : .1; ph = .82; }
  if (mode === 'top') { ph = 1.45; th = 0; y = 0; x = .3; z = tab === 1 ? 5 : 2; d = narrow ? 15 : 19; }
  if (intro < 1) { const k = smooth(0, 1, intro); intro = Math.min(1, intro + dt / 3.2); d = lerp(d * 1.75, d, k); th = lerp(th + .75, th, k); ph = lerp(ph + .25, ph, k); }
  const drag = el.classList.contains('drag'), kk = mode + tab; if (Math.abs(goal.dist - setD) > 1e-6) zoomK = clamp(zoomK * goal.dist / setD, .35, 2.2); if (key !== kk) { if (!drag) { offTh = offPh = 0; zoomK = 1; } key = kk; }
  const r = C.f ? 1 - Math.exp(-dt * 2.4) : 1; C.f = 1; for (const [k, q] of [['x', x], ['y', y], ['z', z], ['th', th], ['ph', ph], ['d', d]]) C[k] += (q - C[k]) * r;
  if (drag) { offTh = goal.th - C.th; offPh = goal.ph - C.ph; } const sw = REDUCE || mode === 'top' || drag ? 0 : Math.sin(t * .28) * .07;
  goal.tgt.set(C.x, C.y, C.z); cam.tgt.copy(goal.tgt); goal.th = cam.th = C.th + offTh + sw; goal.ph = cam.ph = clamp(C.ph + offPh, .05, 1.5); goal.dist = cam.dist = setD = C.d * zoomK;
}

// ================= 毎コマ =================
let lastT = -99, lastTab = -1, ver = -1, W3 = { i: 0, g: [], hold: 0, day: 0 }, fx = 0, fz = 1; const allL = [...Object.values(lD), ...Object.values(lR), ...lC, lU];
const babySpot = T => { const c = KN.B.find(b => b.c === 5 && T > b.t0 - .15 && T < b.t0 + b.d); if (c) return { play: ['bPlay', 'play'], kidA: ['bKid', 'wave'], kidB: ['bBed', 'sleep'], tub: ['bTub', 'play'] }[c.spot]; if (T > 20.6 || T < 6.6) return ['bBed', 'sleep']; const s = KN.at(T); if (s.food > .5) return ['bTab', 'sit']; return ['bPlay', 'play']; };
function sleep(r, ok) { if (ok) { r.g.position.set(5.3, .62, -3.0); r.g.rotation.set(-PI / 2, 0, 0); r.g.rotation.order = 'YXZ'; } }
function tab0(dt, t) {
  const T = KN.T, jump = Math.abs(T - lastT) > .5 || lastTab !== 0 || ver !== KN.ver; const on = KN.play || Math.abs(T - lastT) > 0; lastT = T; let ax = 0, az = 0, an = 0;
  KN.ppl.forEach((p, i) => {
    const r = DL[p.id], cur = KN.cur(T, i), nx = KN.B.find(b => b.p === i && b.t0 >= T && b.t0 < T + .3), b = cur || nx; const meal = KN.at(T).food > .5; let sp = meal ? 'eat' + i : 'rest', act = 'sit', carry = null; if (b) { sp = b.spot; act = b.act; } else if (p.id === 'K' && T > 8 && T < 15) { sp = 'shop'; act = 'out'; }
    if (b && b.spot === 'bin') carry = ['bagT']; if (r.spot.startsWith('rest') && r.back) carry = ['bagS']; if (cur && cur.spot === 'shop' && T > cur.t0 + cur.d * .72) { sp = 'sink'; carry = ['bagS']; }
    const done = live(r, sp, sp === 'sink' && carry ? 'stand' : cur || act === 'sit' ? act : 'stand', act === 'sit' && meal ? 0 : i, dt * (on ? 1 : .0001), jump, { hide: true, carry, sp: 4.6 * Math.max(.8, KN.spd), y: sp === 'rest' && !r.path.length ? .1 : 0 });
    if (b && b.spot !== 'shop') { const w = cur ? 1 : .5; ax += r.pos.x * w; az += r.pos.z * w; an += w; } const l = lD[p.id]; if (r.g.visible) { l.show = true; l.el.classList.toggle('rest', !cur && act === 'sit'); l.show = act !== 'sit' || r.ok; l.set((KN.ppl.length > 1 ? KN.name(p) + '：' : '') + (cur ? cur.n : act === 'sit' ? (meal ? 'ごはん' : 'ひと休み') : sp === 'shop' ? 'おでかけ' : b ? b.n + 'へ' : '')); l.at(r.g.position.x, (r.q[2] + .95) * r.S, r.g.position.z); }
  });
  if (KN.mins()[5]) { const [s, a] = babySpot(T); const ok = live(DL.baby, s, a === 'sleep' ? 'stand' : a, 0, dt * (on ? 1 : .0001), jump, { sp: 3.6, y: s === 'bTab' ? .3 : 0 }); if (a === 'sleep') sleep(DL.baby, ok); }
  if (an) { const k = Math.min(1, dt * 1.6); fx += (ax / an - fx) * k; fz += (az / an - fz) * k; } else fz += (1.6 - fz) * dt;
  setK(KN.at(T), dt); const e = KN.earn(T); drawCoins(e); sky(T);
  e.y.forEach((y, i) => { const l = lC[i]; l.show = !narrow && y > 0; l.set(Math.round(y).toLocaleString() + '円'); l.at(TX(i), .05, 7.95); }); lU.show = KN.T < KN.T0 + 1.8 || KN.T >= KN.T1; lU.set(KN.T >= KN.T1 ? '1日で ' + Math.round(e.Y).toLocaleString() + '円分' : 'コイン1まい＝100円分'); lU.at(TX(2.5), .9, 4.9);
  for (const k in lR) roomL(k, k === 'kids' && !KN.mins()[5] ? 'ねる部屋' : { kitchen: '台所', wc: '洗面・トイレ', bath: 'お風呂', kids: '子ども部屋', living: '居間', hall: 'げんかん', yard: '庭' }[k]);
}
function tab1(dt, t) {
  drawTowers(dt); setK({ line: 1, food: 1, fold: 1 }, dt); sky(10.5); const tm = KN.ppl.reduce((a, p) => a + p.m.reduce((x, y) => x + y, 0), 0) || 1;
  KN.ppl.forEach((p, i) => { const r = DL[p.id], h = thH[p.id] * HC + .02, m = p.m.reduce((x, y) => x + y, 0); r.g.visible = true; r.g.position.set(TWX(i), h, 6.5); r.g.rotation.set(0, .16 - TWX(i) * .04, 0); r.pos.set(2.8, 0, 5.3); r.node = 'o1'; r.spot = ''; apply(r, target(i === KN.sel ? 'wave' : 'stand', t + i), Math.min(1, dt * 7)); props(r, null); const l = lD[p.id]; l.show = true; l.set(KN.name(p) + ' ' + Math.round(m / tm * 100) + '%・' + Math.round(KN.yenOf(p)).toLocaleString() + '円'); l.at(TWX(i), h + 1.95 * r.S + .12, 6.5); });
  if (KN.mins()[5]) { const b = DL.baby; b.g.visible = true; b.g.position.set(TWX(KN.ppl.length - 1) + 1.45, 0, 7.0); b.g.rotation.set(0, -.3, 0); apply(b, target('play', t), .2); b.spot = ''; b.pos.set(2.8, 0, 5.3); b.node = 'o1'; }
  lU.show = true; lU.set('コイン1まい＝500円分（1日）'); lU.at(-.4, -.15, narrow ? 8.4 : 7.7);
}
function tab2(dt, t) {
  const H = KN.H, r = DL.S; if (lastTab !== 2 || ver !== KN.ver) { W3 = { i: 0, k: 0, hold: 0 }; if (lastTab !== 2) { r.pos.set(2.8, 0, 5.3); r.node = 'o1'; r.spot = ''; } }
  const Ts = H.T.filter(x => x.got > 0), q = Ts[W3.i]; let us = Ts.slice(0, W3.i).reduce((a, x) => a + x.got, 0); if (q) { const ok = live(r, q.spot, q.act, 0, dt, false, { hide: true, carry: q.id === 'shop' ? ['bagS'] : null, sp: 5 }); if (ok) W3.k = Math.min(1, W3.k + dt / clamp(q.got / 60 * 1.7, 1.1, 4.5)); us += q.got * W3.k; if (W3.k >= 1) { W3.i++; W3.k = 0; } } else { live(r, 'bye', 'wave', 0, dt, false, { sp: 5 }); W3.hold += dt; if (W3.hold > 6) W3 = { i: 0, k: 0, hold: 0 }; }
  const pr = {}; H.T.forEach(x => { const j = Ts.indexOf(x); pr[x.id] = (j < 0 ? 0 : j < W3.i ? 1 : j === W3.i ? W3.k : 0) * x.got / x.need; }); const g = k => pr[k] === undefined ? 0 : pr[k], cl = KN.pick.clean;
  setK({ dish: 1 - g('kitchen'), wc: 1 - g('wc'), grime: 1 - g('bath'), dust: 1 - g('living'), toy: 1 - g('kids'), trash: 1 - g('hall'), leaf: 1, lint: 1 - g('wash'), line: g('wash'), food: g('cook'), bag: g('shop') }, dt); sky(11);
  for (const k in glow) glow[k].material.opacity = cl ? .42 * g(k) : 0; for (const k in RM) roomL(k, H.T.find(x => x.id === k) ? H.T.find(x => x.id === k).n + ' ' + Math.round(g(k) * 100) + '%' : lR[k].el.textContent.replace(/ \d+%$/, '')); lR.kids.set((KN.mins()[5] ? '子ども部屋' : 'ねる部屋') + (cl ? ' ' + Math.round(g('kids') * 100) + '%' : ''));
  const l = lD.S; if (r.g.visible) { l.show = true; l.set(q ? '来てくれた人：' + q.n : H.T.length ? '今週はここまで！' : 'たのむ家事をえらぶ'); l.at(r.g.position.x, (r.q[2] + .95) * r.S, r.g.position.z); }
  const vd = VD(KN.v), dn = H.used ? us / (H.cap / KN.v) : 0; cal.forEach((c, i) => { const j = vd.indexOf(i), on = j >= 0, now = on && (q ? Math.min(KN.v - 1, Math.floor(dn - 1e-6)) === j : false); c.userData.m.material.color.set(on ? (j < Math.ceil(dn - 1e-6) ? 0x7fd6a0 : 0xffd873) : 0xe9e2d4); c.position.y = now ? .12 + Math.abs(Math.sin(t * 4)) * .1 : 0; }); lU.show = !narrow; lU.set('色のついた曜日に来る（例）'); lU.at(-3.4, -.1, narrow ? 8.5 : 7.9);
}
v.onFrame((t, dt) => {
  clock += KN.play ? dt * Math.min(1.3, Math.max(.7, KN.spd)) : 0; KN.tick(dt); const tab = KN.tab; allL.forEach(l => l.show = false); Object.values(DL).forEach(r => { r.g.visible = false; }); const d2 = KN.play || tab === 1 ? dt : 0;
  coins.visible = tray.visible = tab === 0; tower.visible = rim.visible = tab === 1; cal.forEach(c => c.visible = tab === 2); for (const k in glow) glow[k].visible = tab === 2;
  if (lastTab !== tab && tab === 1) for (const k in thH) thH[k] = 0;
  [() => tab0(dt, t), () => tab1(dt, t), () => tab2(d2, t)][tab](); camera2(dt, t, fx, fz); lastTab = tab; ver = KN.ver; layout();
});
window.__t = Object.assign(window.__t || {}, { v, DL, K, tri: () => renderer.info.render.triangles, calls: () => renderer.info.render.calls });
