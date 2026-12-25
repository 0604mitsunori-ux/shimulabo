// 遊園地を作る：乗り物の部品づくりの道具（柱・骨組み・屋根・レール）
import { THREE, V3, lerp, clamp } from '../../assets/cine/core.js';
import { surf, merge, mesh, rbox, lathe as lathe0, tube, mtx, glass } from '../../assets/cine/mats.js';
import { neonMat, winMat, winMat2, LU } from './lights.js';
export { THREE, V3, lerp, clamp, merge, mesh, rbox, tube, mtx };
// 形のこまかさ（画質に合わせて、丸い物の角の数をへらす）
let LOD = 1; export const setLOD = v => { LOD = v; }; const sg = (n, m = 4) => Math.max(m, Math.round(n * LOD)); export const lathe = (p, n = 24, k = 8) => lathe0(p, sg(n, 6), sg(k, 3));
export const CS = 8, PI = Math.PI, TAU = PI * 2;
export const UP = V3(0, 1, 0);
const Q = new THREE.Quaternion(), A = V3(), B = V3(), S = V3();
const G = {}; const cached = (k, f) => G[k] ||= f();
export const cyl = (n = 8, r2 = 1, open = false) => cylN(sg(n), r2, open); const cylN = (n, r2, open) => cached(`c${n}_${r2}_${open}`, () => new THREE.CylinderGeometry(r2, 1, 1, n, 1, open));
// 計測用
export const PF = window.__pf = {}; export const pf = (k, f) => { const t = performance.now(), r = f(); PF[k] = Math.round((PF[k] || 0) + performance.now() - t); return r; };
export const box = (r = .06) => cached('b' + r, () => new THREE.BoxGeometry(1, 1, 1));
export const sph = (a = 12, b = 8) => sphN(sg(a, 5), sg(b, 4)); const sphN = (a, b) => cached(`s${a}_${b}`, () => new THREE.SphereGeometry(1, a, b));
export const cone = (n = 12) => coneN(sg(n, 5)); const coneN = n => cached('k' + n, () => new THREE.ConeGeometry(1, 1, n));
export const beamM = (a, b, r, rz = r) => { A.set(...a); B.set(...b); const l = A.distanceTo(B) || 1e-3; const m = new THREE.Matrix4(), mid = A.clone().add(B).multiplyScalar(.5); Q.setFromUnitVectors(UP, B.sub(A).normalize()); return m.compose(mid, Q, S.set(r, l, rz)); };
export let MT = null;
export function mats() {
  if (MT) return MT; const o = { side: THREE.FrontSide };
  MT = {
    paint: surf('plastic', { vc: true, rough: .36, rv: .1, bump: .15, scale: .6, envMapIntensity: 1.15 }), steel: surf('metal', { vc: true, rough: .42, metalness: .55, bump: .6 }), gold: surf('metal', { vc: true, rough: .24, metalness: .92, bump: .3, envMapIntensity: 1.5 }),
    mirror: new THREE.MeshStandardMaterial({ color: 0xe8eef2, metalness: 1, roughness: .06, envMapIntensity: 1.5 }),
    wood: surf('plank', { vc: true, scale: .45, rough: .7 }), lumber: surf('wood', { vc: true, scale: .4, rough: .72, bump: .8 }), stone: surf('stone', { vc: true, scale: .35, rough: .85 }), brick: surf('brick', { vc: true, scale: .42, rough: .88 }), conc: surf('concrete', { vc: true, scale: .25, rough: .9 }), plaster: surf('plaster', { vc: true, scale: .4, rough: .85 }), asph: surf('asphalt', { vc: true, scale: .25, rough: .8, world: true }),
    cloth: surf('fabric', { vc: true, scale: 1.1, rough: .82, bump: .5, side: THREE.DoubleSide }), roof: surf('roof', { vc: true, scale: .22, rough: .72 }), leaf: surf('leaf', { vc: true, scale: 1.4, rough: .7, bump: 1.4 }), glass: glass({ opacity: .3, color: 0xbfe2ee, depthWrite: false, envMapIntensity: 2.2 }), neon: neonMat, win: winMat, win2: winMat2,
  }; return MT;
}
const NOCAST = ['glass', 'neon', 'gold', 'steel', 'win', 'win2', 'conc', 'brick', 'mirror', 'asph'];
// 部品をためて、材質ごとに1つの形にまとめる
export class Parts {
  constructor() { this.m = {}; }
  add(k, g, M, c) { (this.m[k] ||= []).push([g, M ?? null, c]); return this; }
  beam(k, a, b, r, c, n = 6, rz) { return this.add(k, cyl(n, 1, r < .2), beamM(a, b, r, rz), c); }
  bar(k, a, b, w, c, d = w) { return this.add(k, box(), beamM(a, b, w, d), c); }                 // 角材
  box(k, x, y, z, w, h, d, c, ry = 0) { return this.add(k, box(), mtx(x, y, z, 0, ry, 0, w, h, d), c); }
  rb(k, x, y, z, w, h, d, c, r = .08, ry = 0, s = 1) { if (LOD < .8 && r <= .12 && Math.max(w, h, d) < 40) return this.box(k, x, y, z, w, h, d, c, ry); return this.add(k, rbox(w, h, d, r, s), mtx(x, y, z, 0, ry, 0), c); }
  ball(k, x, y, z, r, c, a = 12, b = 8) { return this.add(k, sph(a, b), mtx(x, y, z, 0, 0, 0, r), c); }
  into(P, M) { for (const k in this.m) for (const [g, m, c] of this.m[k]) P.add(k, g, m ? M.clone().multiply(m) : M.clone(), c); return P; }
  build(parent, { cast = true, skip = [] } = {}) { mats(); const out = {}; for (const k in this.m) { const o = mesh(merge(this.m[k]), MT[k], 0, 0, 0, { cast: cast && !NOCAST.includes(k) && !skip.includes(k), recv: k !== 'neon', parent }); if (k === 'glass') o.renderOrder = 4; out[k] = o; } return out; }
  geo(k) { return merge(this.m[k]); }
}
export const inst = (g, m, n, parent, { cast = true, recv = true } = {}) => { if (m.vertexColors && !g.attributes.color) g.setAttribute('color', new THREE.BufferAttribute(new Float32Array(g.attributes.position.count * 3).fill(1), 3)); const o = new THREE.InstancedMesh(g, m, n); o.castShadow = cast; o.receiveShadow = recv; o.frustumCulled = false; parent?.add(o); return o; };
// 中心のまわりの面（屋根・天幕）。prof=[[半径,高さ],…] を a0〜a1 の角度で
export function fan(prof, a0, a1, n = 3, scal = 0) { const P = [], I = [], m = prof.length; for (let i = 0; i <= n; i++) { const a = a0 + (a1 - a0) * i / n, u = i / n; for (let j = 0; j < m; j++) { const [r, y] = prof[j], d = scal && j === m - 1 ? -scal * Math.sin(u * PI) : 0; P.push(Math.sin(a) * r, y + d, Math.cos(a) * r); } } for (let i = 0; i < n; i++) for (let j = 0; j < m - 1; j++) { const a = i * m + j, b = a + m; I.push(a, a + 1, b, b, a + 1, b + 1); } const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setIndex(I); g.computeVertexNormals(); return g; }
// しま模様の屋根
export const stripes = (Pt, k, prof, n, cols, M, seg = 2, scal = 0) => { for (let i = 0; i < n; i++) Pt.add(k, fan(prof, i / n * TAU, (i + 1) / n * TAU, seg, scal), M ?? null, cols[i % cols.length]); return Pt; };
// 四角い屋根（寄せ棟）。w,d=軒の広さ rw,rd=むねの広さ
export function hip(w, d, h, rw = 0, rd = 0, sag = 0) { const P = [], b = [[-w / 2, 0, d / 2], [w / 2, 0, d / 2], [w / 2, 0, -d / 2], [-w / 2, 0, -d / 2]], t = [[-rw / 2, h, rd / 2], [rw / 2, h, rd / 2], [rw / 2, h, -rd / 2], [-rw / 2, h, -rd / 2]]; const N = 4; for (let i = 0; i < 4; i++) { const j = (i + 1) % 4; for (let q = 0; q < N; q++) { const k0 = q / N, k1 = (q + 1) / N, L = (a, c, k) => [lerp(a[0], c[0], k), lerp(a[1], c[1], k) - sag * Math.sin(k * PI), lerp(a[2], c[2], k)]; const a = L(b[i], t[i], k0), c = L(b[j], t[j], k0), e = L(b[j], t[j], k1), f = L(b[i], t[i], k1); P.push(...a, ...c, ...e, ...a, ...e, ...f); } } const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.computeVertexNormals(); return g; }
// 文字の看板（夜は光る）
export function sign(text, w, h, { bg = '#b3261e', fg = '#fff6dc', border = '#ffcf6a', font = 900, parent, x = 0, y = 0, z = 0, ry = 0, em = 1.5 } = {}) {
  const cv = document.createElement('canvas'), W = cv.width = 1024, H = cv.height = Math.round(1024 * h / w), g = cv.getContext('2d'); const draw = t => { g.clearRect(0, 0, W, H); const r = H * .22; g.fillStyle = bg; g.beginPath(); g.roundRect(0, 0, W, H, r); g.fill(); g.strokeStyle = border; g.lineWidth = H * .06; g.beginPath(); g.roundRect(H * .07, H * .07, W - H * .14, H - H * .14, r * .8); g.stroke(); let s = H * .56; g.font = `${font} ${s}px "Hiragino Maru Gothic ProN","Zen Maru Gothic","Yu Gothic","Meiryo",sans-serif`; const m = g.measureText(t).width; if (m > W * .86) { s *= W * .86 / m; g.font = `${font} ${s}px "Hiragino Maru Gothic ProN","Zen Maru Gothic","Yu Gothic","Meiryo",sans-serif`; } g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillStyle = 'rgba(0,0,0,.3)'; g.fillText(t, W / 2 + 4, H * .54 + 6); g.fillStyle = fg; g.fillText(t, W / 2, H * .54); }; draw(text);
  const t = new THREE.CanvasTexture(cv); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; const m = new THREE.MeshStandardMaterial({ map: t, emissiveMap: t, emissive: 0xffffff, emissiveIntensity: 0, roughness: .45, alphaTest: .5 }); m.userData.sign = em; SIGNS.push(m); const o = mesh(new THREE.PlaneGeometry(w, h), m, x, y, z, { parent, cast: false }); o.rotation.y = ry; o.set = s => { draw(s); t.needsUpdate = true; }; return o;
}
export const SIGNS = [];
// ───── 線路 ───── 点をなめらかに通る閉じた道。M(s) で、その場所の向き（横・上・前）
export class Track {
  constructor(pts, { n = 640, bank = 0, lift = [0, 0], v0 = 2, flat = false } = {}) {
    const c = new THREE.CatmullRomCurve3(pts.map(p => V3(...p)), true, 'centripetal'); c.arcLengthDivisions = 1500; this.L = c.getLength(); this.n = n; this.c = c; this.P = []; this.T = []; this.U = []; this.X = []; for (let i = 0; i < n; i++) { this.P.push(c.getPointAt(i / n)); } const W = i => (i + n) % n, ds = this.L / n; for (let i = 0; i < n; i++) this.T.push(this.P[W(i + 1)].clone().sub(this.P[W(i - 1)]).normalize()); let top = 0; for (const p of this.P) top = Math.max(top, p.y); this.top = top;
    const raw = []; for (let i = 0; i < n; i++) { const k = this.T[W(i + 1)].clone().sub(this.T[W(i - 1)]).multiplyScalar(1 / (2 * ds)); k.y = 0; const v2 = Math.max(0, 2 * 9.8 * (top - this.P[i].y)) * .8 + v0 * v0; raw.push(V3(0, 9.8, 0).addScaledVector(k, bank ? v2 * bank : 0)); } const sm = Math.round(7 / ds);
    for (let i = 0; i < n; i++) { const u = V3(); for (let j = -sm; j <= sm; j++) u.add(raw[W(i + j)]); u.normalize(); u.addScaledVector(this.T[i], -u.dot(this.T[i])).normalize(); this.U.push(u); this.X.push(u.clone().cross(this.T[i]).normalize()); }
  }
  i(s) { return ((s / this.L % 1 + 1) % 1) * this.n; }
  at(s, o = {}) { const f = this.i(s), a = Math.floor(f) % this.n, b = (a + 1) % this.n, k = f - Math.floor(f); o.p = (o.p || V3()).lerpVectors(this.P[a], this.P[b], k); o.t = (o.t || V3()).lerpVectors(this.T[a], this.T[b], k).normalize(); o.u = (o.u || V3()).lerpVectors(this.U[a], this.U[b], k).normalize(); o.x = (o.x || V3()).copy(o.u).cross(o.t).normalize(); return o; }
  M(s, up = 0, out = new THREE.Matrix4(), side = 0) { const o = this.at(s, this._o ||= {}); o.p.addScaledVector(o.u, up).addScaledVector(o.x, side); return out.makeBasis(o.x, o.u, o.t).setPosition(o.p); }
  y(s) { const f = this.i(s), a = Math.floor(f) % this.n; return lerp(this.P[a].y, this.P[(a + 1) % this.n].y, f - Math.floor(f)); }
  // 線路にそって断面をのばす。sec=[[横,上],…]
  sweep(sec, { closedSec = true, i0 = 0, i1 = this.n, step = 1 } = {}) { const P = [], I = [], m = sec.length, R = []; for (let i = i0; i <= i1; i += step) R.push(i % this.n); for (const i of R) for (const [x, y] of sec) { const p = this.P[i]; P.push(p.x + this.X[i].x * x + this.U[i].x * y, p.y + this.X[i].y * x + this.U[i].y * y, p.z + this.X[i].z * x + this.U[i].z * y); } const w = closedSec ? m : m - 1; for (let i = 0; i < R.length - 1; i++) for (let j = 0; j < w; j++) { const a = i * m + j, b = i * m + (j + 1) % m; I.push(a, a + m, b, b, a + m, b + m); } const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setIndex(I); g.computeVertexNormals(); return g; }
  rail(x, y, r, k = 6, o) { return this.sweep(Array.from({ length: k }, (_, i) => [x + Math.cos(-i / k * TAU) * r, y + Math.sin(-i / k * TAU) * r]), o); }
  curv(i) { const n = this.n, W = i => (i + n) % n, ds = this.L / n; return this.T[W(i + 4)].distanceTo(this.T[W(i - 4)]) / (8 * ds); }
}
