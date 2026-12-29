// サンタの世界一周 3D：部品を足していく道具・名前の札・まとめて描く道具
import { THREE } from '../../assets/cine/core.js';
import { rbox, tube, lathe, merge, mtx, surf } from '../../assets/cine/mats.js';
export const PI = Math.PI, TAU = PI * 2, H = Math.hypot, cl = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v)), mixn = (a, b, k) => a + (b - a) * k, sm = (a, b, x) => { const k = cl((x - a) / (b - a)); return k * k * (3 - 2 * k); };
const box = (w, h, d) => new THREE.BoxGeometry(w, h, d), cyl = (a, b, h, n = 18) => new THREE.CylinderGeometry(a, b, h, n);
// 部品を足していく（y は下のはし）。out() で材質ごとに1つにまとめる
export class Bag {
  constructor() { this.P = {}; }
  add(m, g, M, c = 0xffffff) { (this.P[m] ||= []).push([g, M || mtx(), c]); return this; }
  b(m, c, w, h, d, x, y, z, { ry = 0, r = 0, rx = 0, rz = 0 } = {}) { return this.add(m, r ? rbox(w, h, d, r, r > .05 ? 3 : 1) : box(w, h, d), mtx(x, y + h / 2, z, rx, ry, rz), c); }
  c(m, c, r0, r1, h, x, y, z, n = 14) { return this.add(m, cyl(r0, r1, h, n), mtx(x, y + h / 2, z), c); }
  h(m, c, r, l, x, y, z, ax = 'x', n = 10) { return this.add(m, cyl(r, r, l, n), mtx(x, y, z, ax === 'z' ? PI / 2 : 0, 0, ax === 'x' ? PI / 2 : 0), c); }
  s(m, c, r, x, y, z, sx = 1, sy = 1, sz = 1, n = 14) { return this.add(m, new THREE.SphereGeometry(r, n, n * .7 | 0), mtx(x, y, z, 0, 0, 0, sx, sy, sz), c); }
  l(m, c, p, x, y, z, n = 24, k = 18) { return this.add(m, lathe(p, n, k), mtx(x, y, z), c); }
  t(m, c, p, r, o) { return this.add(m, tube(p, r, { seg: 14, rad: 7, ...o }), null, c); }
  // かべ：四角いあなをあける。ax='z'（正面のかべ）か 'x'（横のかべ）
  w(m, c, ax, at, th, a0, a1, y0, y1, HL = []) { const X = [...new Set([a0, a1, ...HL.flatMap(h => [h[0], h[1]])])].filter(x => x >= a0 - 1e-6 && x <= a1 + 1e-6).sort((p, q) => p - q), put = (a, b, y, z) => { if (b - a < .002 || z - y < .002) return; const l = b - a, q = z - y; this.add(m, ax === 'z' ? box(l, q, th) : box(th, q, l), ax === 'z' ? mtx((a + b) / 2, (y + z) / 2, at) : mtx(at, (y + z) / 2, (a + b) / 2), c); }; for (let i = 0; i < X.length - 1; i++) { const p = X[i], q = X[i + 1]; let y = y0; for (const h of HL.filter(h => h[0] <= p + 1e-6 && h[1] >= q - 1e-6).sort((s, t) => s[2] - t[2])) { put(p, q, y, h[2]); y = h[3]; } put(p, q, y, y1); } return this; }
  out(M, to, { cast = true } = {}) { const L = {}; for (const k in this.P) { const o = L[k] = new THREE.Mesh(merge(this.P[k]), M[k]); o.castShadow = cast && k !== 'glass'; o.receiveShadow = true; o.name = k; to.add(o); } this.L = L; return this; }
}
export function mats() {
  const S = o => new THREE.MeshStandardMaterial({ vertexColors: true, ...o }), P = o => new THREE.MeshPhysicalMaterial({ vertexColors: true, ...o }), M = {};
  M.matte = S({ roughness: .7 }); M.lac = P({ roughness: .34, clearcoat: .9, clearcoatRoughness: .12 }); M.steel = S({ roughness: .36, metalness: .85, envMapIntensity: 1.2 }); M.wood = surf('wood', { vc: true, scale: .6, bump: .4, rough: .62 }); M.wall = surf('plaster', { vc: true, scale: .5, bump: .2, rough: .86, rv: .1 }); M.conc = surf('concrete', { vc: true, scale: .32, bump: .5, rough: .88 }); M.roof = surf('roof', { vc: true, scale: .42, bump: 1.2, rough: .52 }); M.asph = surf('asphalt', { vc: true, scale: .6, bump: .7, rough: .92 }); M.tile = surf('tile', { vc: true, scale: .6, bump: .4, rough: .7 }); M.soil = surf('soil', { vc: true, scale: .3, bump: 1, rough: .95 }); M.grass = surf('grass', { vc: true, scale: .3, bump: 1.3, rough: .95 }); M.sand = surf('sand', { vc: true, scale: .3, bump: .8, rough: .95 }); M.rust = surf('rust', { vc: true, scale: .6, bump: .4, rough: .6 });
  M.win = P({ roughness: .05, metalness: .1, envMapIntensity: 1.5, clearcoat: 1 }); M.dark = S({ roughness: .95, envMapIntensity: .25 }); return M;
}
export class Bits {
  constructor(parent, n, { order = 8 } = {}) {
    const g = this.g = new THREE.InstancedBufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute([-1, -1, 0, 1, -1, 0, 1, 1, 0, -1, 1, 0], 3)); g.setIndex([0, 1, 2, 0, 2, 3]); this.n = n; this.a = new THREE.InstancedBufferAttribute(new Float32Array(n * 4), 4); this.b = new THREE.InstancedBufferAttribute(new Float32Array(n * 4), 4); g.setAttribute('a', this.a); g.setAttribute('b', this.b); g.instanceCount = 0;
    this.o = new THREE.Mesh(g, new THREE.ShaderMaterial({ transparent: true, depthWrite: false, toneMapped: false, vertexShader: 'attribute vec4 a,b;varying vec2 u;varying vec4 k;void main(){u=position.xy;k=b;vec4 p=viewMatrix*vec4(a.xyz,1.);p.xy+=position.xy*a.w;gl_Position=projectionMatrix*p;}', fragmentShader: 'varying vec2 u;varying vec4 k;void main(){float r=length(u);if(r>1.)discard;vec3 n=vec3(u,sqrt(1.-r*r));float d=.66+.34*dot(n,normalize(vec3(-.4,.8,.5)));gl_FragColor=vec4(k.rgb*d,k.a*smoothstep(1.,.25,r));}' })); this.o.frustumCulled = false; this.o.renderOrder = order; this.o.userData.noMirror = true; parent.add(this.o); this.i = 0;
  }
  begin() { this.i = 0; } add(x, y, z, s, r, g, b, a = 1) { if (this.i >= this.n) return; this.a.setXYZW(this.i, x, y, z, s); this.b.setXYZW(this.i++, r, g, b, a); } end() { this.g.instanceCount = this.i; this.a.needsUpdate = this.b.needsUpdate = true; }
}
export const fit = (c, w, h, f) => { const t = Math.tan(f * PI / 360), a = c.cw / c.ch; return Math.max(w / 2 / (t * a), h / 2 / t); };
export const lab = (c, t, cls = '') => { const L = c.label(t, new THREE.Vector3(), { cls: 'st-l ' + cls, html: true }).show(false); let q = t, k = null; L.set = s => { if (s !== q) { q = s; L.s.innerHTML = s; L.w = 0; } return L; }; L.kind = s => { if (s !== k) { k = s; L.d.dataset.k = s; } return L; }; return L; };
export const follow = (c, me, v, o) => { const g = c.c1_; if (o.snap) me.zk = 1; else if (me.ld && Math.abs(g.dist / me.ld - 1) > 1e-5) me.zk = Math.max(.25, Math.min(1.8, me.zk * g.dist / me.ld)); const { th, ph, ...w } = v; c.view({ ...(o.snap ? v : w), dist: v.dist * (me.zk || 1) }, o); me.ld = g.dist; };
// 看板：f(g,W,H) で絵をかく
export function sign(w, h, f, px = 120) { const cv = document.createElement('canvas'); cv.width = Math.round(w * px); cv.height = Math.round(h * px); const g = cv.getContext('2d'); f(g, cv.width, cv.height); const t = new THREE.CanvasTexture(cv); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshStandardMaterial({ map: t, roughness: .5, envMapIntensity: .7 })); }
export const inst = (g, m, n, parent, { cast = true } = {}) => { const o = new THREE.InstancedMesh(g, m, n); o.castShadow = cast; o.receiveShadow = true; o.frustumCulled = false; o.count = 0; o.instanceMatrix.setUsage(THREE.DynamicDrawUsage); parent.add(o); o.i = 0; o.begin = () => { o.i = 0; }; o.put = (M, c) => { if (o.i >= n) return; o.setMatrixAt(o.i, M); if (c) o.setColorAt(o.i, c); o.i++; }; o.end = () => { o.count = o.i; o.instanceMatrix.needsUpdate = true; if (o.instanceColor) o.instanceColor.needsUpdate = true; }; return o; };
