// 博物館 3D：材質（展示を上から照らすスポットライトつき）と、まるい形をつなげて作る道具
import { THREE, V3, clamp, smooth } from '../../assets/cine/core.js';
import { onMat } from '../../assets/cine/sky.js';
import { surf, tube, lathe, rbox, merge, mtx } from '../../assets/cine/mats.js';
export const U = 3.5, PI = Math.PI, TAU = PI * 2;
// 展示のスポットライト：どのマスにも、上の前から暖かい光、うしろから青白い光（本物のライトをふやさずに、材質の中で計算する）
export const SP = { qC: { value: V3(1, .86, .66) }, qR: { value: V3(.62, .78, 1) }, qK: { value: 1 }, qN: { value: 0 } };
export function spot(m, tag = '', { k = 1, under = '' } = {}) {
  const pre = m.onBeforeCompile, key = m.customProgramCacheKey?.() || ''; m.userData.sk = { value: k };
  m.onBeforeCompile = (s, r) => {
    pre?.call(m, s, r); Object.assign(s.uniforms, SP, { qM: m.userData.sk }); s.vertexShader = 'varying vec3 vSw;\n' + s.vertexShader.replace('#include <project_vertex>', '#include <project_vertex>\n{vec4 sw=vec4(transformed,1.);\n#ifdef USE_INSTANCING\nsw=instanceMatrix*sw;\n#endif\nvSw=(modelMatrix*sw).xyz;}');
    s.fragmentShader = 'varying vec3 vSw;uniform vec3 qC,qR;uniform float qK,qN,qM;\n' + s.fragmentShader.replace('#include <lights_fragment_begin>', `#include <lights_fragment_begin>
{vec2 cq=vec2(fract(vSw.x/${U.toFixed(2)})-.5,fract(vSw.z/${U.toFixed(2)}+.5)-.5)*${U.toFixed(2)};float cr=smoothstep(2.3,.7,length(cq));${under}
vec3 a=vec3(-1.5,5.8,2.3)-vec3(cq.x,vSw.y,cq.y),b=vec3(1.7,5.2,-2.1)-vec3(cq.x,vSw.y,cq.y);IncidentLight dl;dl.visible=true;
dl.direction=normalize((viewMatrix*vec4(a,0.)).xyz);dl.color=qC*qK*qM*cr*46./(4.+dot(a,a));RE_Direct(dl,geometryPosition,geometryNormal,geometryViewDir,geometryClearcoatNormal,material,reflectedLight);
dl.direction=normalize((viewMatrix*vec4(b,0.)).xyz);dl.color=qR*qK*qM*cr*20./(4.+dot(b,b));RE_Direct(dl,geometryPosition,geometryNormal,geometryViewDir,geometryClearcoatNormal,material,reflectedLight);}`);
  }; m.customProgramCacheKey = () => key + 'sp' + tag; return m;
}
const St = o => new THREE.MeshStandardMaterial(o), Ph = o => new THREE.MeshPhysicalMaterial(o);
// 全部の展示で使う材質（色は頂点に入れる）
export function makeMats() {
  const M = {};
  M.bone = spot(surf('stone', { vc: true, scale: 1.6, bump: .55, rough: .62, rv: .2 })); M.gran = spot(surf('marble', { vc: true, scale: .9, bump: .04, rough: .24, rv: .1, clearcoat: .8, clearcoatRoughness: .08, envMapIntensity: .8 })); M.stone = spot(surf('stone', { vc: true, scale: .9, bump: .5, rough: .7 })); M.rock = spot(surf('rock', { vc: true, scale: .9, bump: 1.1, rough: .85 }));
  M.clay = spot(surf('sand', { vc: true, scale: 1.8, bump: .55, rough: .86 })); M.wood = spot(surf('wood', { vc: true, scale: .9, bump: .5, rough: .55, clearcoat: .3, clearcoatRoughness: .35 })); M.cloth = spot(surf('fabric', { vc: true, scale: 2.2, bump: .8, rough: .92, sheen: .5, sheenRoughness: .5 })); M.fur = spot(surf('grass', { vc: true, scale: 1.4, bump: 1.0, rough: .95 }));
  M.matte = spot(St({ vertexColors: true, roughness: .62 }), 'st'); M.lac = spot(Ph({ vertexColors: true, roughness: .30, clearcoat: 1, clearcoatRoughness: .08 }), 'ph'); M.steel = spot(St({ vertexColors: true, roughness: .34, metalness: .85, envMapIntensity: 1.25 }), 'st'); M.brass = spot(St({ color: 0xffffff, vertexColors: true, roughness: .26, metalness: 1, envMapIntensity: 1.3 }), 'st');
  M.glass = Ph({ color: 0xe8f6fa, roughness: .02, transparent: true, opacity: .045, clearcoat: 1, clearcoatRoughness: .02, envMapIntensity: 1.1, depthWrite: false }); M.glass.userData.glass = 1;
  // 宝石：面ごとに平らで、中からも光る
  M.gem = spot(onMat(Ph({ vertexColors: true, roughness: .06, clearcoat: 1, clearcoatRoughness: .02, envMapIntensity: 1.9, flatShading: true }), 'hkgem', s => { s.uniforms.qN = SP.qN; s.fragmentShader = s.fragmentShader.replace('#include <emissivemap_fragment>', '#include <emissivemap_fragment>\nfloat gf=pow(1.-abs(dot(normalize(vViewPosition),normal)),2.);totalEmissiveRadiance+=diffuseColor.rgb*(.10+.60*gf)*(.40+.75*qK);'); }), 'gem'); // qK＝展示の明かり
  M.glow = new THREE.MeshBasicMaterial({ vertexColors: true, toneMapped: false }); M.glow.userData.glow = 1; return M;
}
// ───── なめらかにつながる形（まるいかたまりを足したり、ほったりする） ─────
export const smin = (a, b, k) => { const h = Math.max(k - Math.abs(a - b), 0) / k; return Math.min(a, b) - h * h * k * .25; }, smax = (a, b, k) => -smin(-a, -b, k);
export const cap = (x, y, z, a, b, r0, r1 = r0) => { const bx = b[0] - a[0], by = b[1] - a[1], bz = b[2] - a[2], px = x - a[0], py = y - a[1], pz = z - a[2], t = clamp((px * bx + py * by + pz * bz) / (bx * bx + by * by + bz * bz)); return Math.hypot(px - bx * t, py - by * t, pz - bz * t) - (r0 + (r1 - r0) * t); };
export const ell = (x, y, z, c, r) => { const a = (x - c[0]) / r[0], b = (y - c[1]) / r[1], d = (z - c[2]) / r[2], k = Math.hypot(a, b, d), g = Math.hypot(a / r[0], b / r[1], d / r[2]); return g < 1e-9 ? -Math.min(...r) : k * (k - 1) / g; };
export const noise = (() => { const h = (x, y, z) => { let n = Math.imul(x, 374761393) ^ Math.imul(y, 668265263) ^ Math.imul(z, 2147483647 ^ 91138233); n = Math.imul(n ^ n >>> 13, 1274126177); return ((n ^ n >>> 16) >>> 0) / 4294967296; }; return (x, y, z) => { const i = Math.floor(x), j = Math.floor(y), k = Math.floor(z), f = t => t * t * (3 - 2 * t), a = f(x - i), b = f(y - j), c = f(z - k), L = (p, q, t) => p + (q - p) * t; return L(L(L(h(i, j, k), h(i + 1, j, k), a), L(h(i, j + 1, k), h(i + 1, j + 1, k), a), b), L(L(h(i, j, k + 1), h(i + 1, j, k + 1), a), L(h(i, j + 1, k + 1), h(i + 1, j + 1, k + 1), a), b), c) * 2 - 1; }; })();
// f(x,y,z)<0 の中身を、なめらかな面にする。b=[[小さい角],[大きい角]] n=いちばん長い辺を何こに分けるか col=(x,y,z,法線)=>色
export function nets(f, b, n, col) {
  const D = [0, 1, 2].map(i => b[1][i] - b[0][i]), s = Math.max(...D) / n, N = D.map(d => Math.ceil(d / s) + 1), [nx, ny, nz] = N, G = new Float32Array(nx * ny * nz), at = (i, j, k) => i + nx * (j + ny * k); for (let k = 0, q = 0; k < nz; k++) for (let j = 0; j < ny; j++) for (let i = 0; i < nx; i++) G[q++] = f(b[0][0] + i * s, b[0][1] + j * s, b[0][2] + k * s);
  const V = new Int32Array(nx * ny * nz).fill(-1), P = [], C = [[0, 0, 0], [1, 0, 0], [0, 1, 0], [1, 1, 0], [0, 0, 1], [1, 0, 1], [0, 1, 1], [1, 1, 1]], E = [[0, 1], [2, 3], [4, 5], [6, 7], [0, 2], [1, 3], [4, 6], [5, 7], [0, 4], [1, 5], [2, 6], [3, 7]], g = new Float32Array(8);
  for (let k = 0; k < nz - 1; k++) for (let j = 0; j < ny - 1; j++) for (let i = 0; i < nx - 1; i++) { let m = 0; for (let c = 0; c < 8; c++) { g[c] = G[at(i + C[c][0], j + C[c][1], k + C[c][2])]; if (g[c] < 0) m |= 1 << c; } if (m === 0 || m === 255) continue; let x = 0, y = 0, z = 0, w = 0; for (const [a, d] of E) { if ((g[a] < 0) === (g[d] < 0)) continue; const t = g[a] / (g[a] - g[d]); x += C[a][0] + (C[d][0] - C[a][0]) * t; y += C[a][1] + (C[d][1] - C[a][1]) * t; z += C[a][2] + (C[d][2] - C[a][2]) * t; w++; } V[at(i, j, k)] = P.length / 3; P.push(b[0][0] + (i + x / w) * s, b[0][1] + (j + y / w) * s, b[0][2] + (k + z / w) * s); }
  const I = [], quad = (a, b2, c, d, fl) => { if (a < 0 || b2 < 0 || c < 0 || d < 0) return; fl ? I.push(a, b2, c, a, c, d) : I.push(a, c, b2, a, d, c); }; for (let k = 1; k < nz - 1; k++) for (let j = 1; j < ny - 1; j++) for (let i = 1; i < nx - 1; i++) { const o = G[at(i, j, k)] < 0; if (o !== G[at(i + 1, j, k)] < 0) quad(V[at(i, j - 1, k - 1)], V[at(i, j, k - 1)], V[at(i, j, k)], V[at(i, j - 1, k)], o); if (o !== G[at(i, j + 1, k)] < 0) quad(V[at(i - 1, j, k - 1)], V[at(i - 1, j, k)], V[at(i, j, k)], V[at(i, j, k - 1)], o); if (o !== G[at(i, j, k + 1)] < 0) quad(V[at(i - 1, j - 1, k)], V[at(i, j - 1, k)], V[at(i, j, k)], V[at(i - 1, j, k)], o); }
  const nv = P.length / 3, Nn = new Float32Array(nv * 3), Cc = new Float32Array(nv * 3), e = s * .5, c = new THREE.Color(); for (let i = 0; i < nv; i++) { const x = P[i * 3], y = P[i * 3 + 1], z = P[i * 3 + 2]; let a = f(x + e, y, z) - f(x - e, y, z), d = f(x, y + e, z) - f(x, y - e, z), h = f(x, y, z + e) - f(x, y, z - e); const l = Math.hypot(a, d, h) || 1; Nn[i * 3] = a / l; Nn[i * 3 + 1] = d / l; Nn[i * 3 + 2] = h / l; c.set(col ? (typeof col === 'function' ? col(x, y, z, [a / l, d / l, h / l]) : col) : 0xffffff); c.toArray(Cc, i * 3); }
  const o = new THREE.BufferGeometry(); o.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); o.setAttribute('normal', new THREE.BufferAttribute(Nn, 3)); o.setAttribute('color', new THREE.BufferAttribute(Cc, 3)); o.setIndex(I); return o;
}
export const mixC = (a, b, k) => new THREE.Color(a).lerp(new THREE.Color(b), clamp(k)).getHex();
// よく使う形
export const box = (w, h, d) => new THREE.BoxGeometry(w, h, d), cyl = (a, b, h, n = 24, o = false) => new THREE.CylinderGeometry(a, b, h, n, 1, o), ball = (r, a = 24, b = 16) => new THREE.SphereGeometry(r, a, b), tor = (R, r, a = 10, b = 48, arc = TAU) => new THREE.TorusGeometry(R, r, a, b, arc);
export { tube, lathe, rbox, merge, mtx, smooth, clamp };
// 2点を結ぶ棒
export const rod = (a, b, r0, r1 = r0, n = 10) => { const A = V3(...a), B = V3(...b), d = B.clone().sub(A), L = d.length(), m = new THREE.Matrix4().compose(A.clone().add(B).multiplyScalar(.5), new THREE.Quaternion().setFromUnitVectors(V3(0, 1, 0), d.normalize()), V3(1, 1, 1)); return new THREE.CylinderGeometry(r1, r0, L, n).applyMatrix4(m); };
// 外側の輪かくと穴から、あつみのある板（真ん中が z=0）
export const slab = (pts, t, { holes = [], bevel = .01, seg = 2, curve = 16 } = {}) => { const S = Array.isArray(pts) ? new THREE.Shape(pts.map(p => new THREE.Vector2(...p))) : pts; for (const h of holes) S.holes.push(Array.isArray(h) ? new THREE.Path(h.map(p => new THREE.Vector2(...p))) : h); return new THREE.ExtrudeGeometry(S, { depth: Math.max(.001, t - bevel * 2), bevelEnabled: bevel > 0, bevelThickness: bevel, bevelSize: bevel, bevelSegments: seg, curveSegments: curve }).translate(0, 0, -t / 2 + bevel); };
export const smoothPts = (p, n = 8, closed = true) => { const c = new THREE.CatmullRomCurve3(p.map(q => V3(q[0], q[1], 0)), closed, 'centripetal'); return c.getPoints(p.length * n).slice(0, closed ? -1 : undefined).map(v => [v.x, v.y]); };
// 絵や文字のはり紙
export const canvas = (w, h, fn, srgb = true) => { const cv = document.createElement('canvas'); cv.width = w; cv.height = h; fn(cv.getContext('2d'), w, h); const t = new THREE.CanvasTexture(cv); if (srgb) t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t; };
