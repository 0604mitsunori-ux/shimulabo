// 紙飛行機の模型：A4の紙を折った形（3つの折り方）。前は -z、上は +y。長さはメートル（本当の大きさ）
import { THREE, V3 } from '../../assets/cine/core.js';
import { onMat, fogUniforms } from '../../assets/cine/sky.js';
import { patTex, tube, merge } from '../../assets/cine/mats.js';
const Q = new URL(import.meta.url).search, { clamp, lerp, smooth, rng, fbm } = await import('./world.js' + Q);
// L=長さ hs=片方のつばさのはば n0=先のはば(片側) le=つばさのはしが始まる所(z) te=うしろのはしの張り出し d=胴の深さ di=つばさの上がり角 fl=上に重なる紙 [先からの長さ, はば]
export const SHAPE = {
  normal: { L: .24, hs: .095, n0: .010, le: .075, te: -.004, d: .036, di: .13, fl: [[.205, .064], [.118, .05]], cam: .0035 },
  narrow: { L: .297, hs: .062, n0: .0015, le: .1235, te: -.003, d: .042, di: .1, fl: [[.262, .047], [.176, .036]], cam: .002 },
  wide: { L: .15, hs: .135, n0: .046, le: -.012, te: .0, d: .024, di: .11, fl: [[.062, .118], [.036, .09]], cam: .006 },
};
const TX = .3;   // 絵がおおう広さ(m)
function paperTex(k) {
  const s = SHAPE[k], n = 1024, cv = document.createElement('canvas'); cv.width = cv.height = n; const g = cv.getContext('2d'), X = x => (x / TX + .5) * n, Z = z => (z / TX + .5) * n, zn = -s.L / 2, r = rng(k.length * 7); g.fillStyle = '#f7f5ee'; g.fillRect(0, 0, n, n);
  // うすい汚れと、紙のむら
  for (let i = 0; i < 260; i++) { g.fillStyle = r() < .5 ? 'rgba(255,255,255,.05)' : 'rgba(120,110,90,.02)'; g.beginPath(); g.ellipse(r() * n, r() * n, 20 + r() * 90, 10 + r() * 50, r() * 3, 0, 7); g.fill(); }
  const poly = (P, m = 1) => { g.beginPath(); P.forEach(([x, z], i) => i ? g.lineTo(X(x * m), Z(z)) : g.moveTo(X(x * m), Z(z))); }; const line = (a, b, w, c) => { g.strokeStyle = c; g.lineWidth = w; g.lineCap = 'round'; for (const m of [-1, 1]) { g.beginPath(); g.moveTo(X(a[0] * m), Z(a[1])); g.lineTo(X(b[0] * m), Z(b[1])); g.stroke(); } };
  const F = s.fl.map(([l, w]) => k === 'wide' ? [[0, zn], [s.n0, zn], [w, zn + l * .82], [w * .96, zn + l], [0, zn + l]] : [[0, zn], [s.n0, zn], [w, zn + l], [0, zn + l * .97]]);
  // 上に重なった紙のふち：片側に影、もう片側に光
  for (const P of F) for (const m of [-1, 1]) { g.save(); poly(P, m); g.shadowColor = 'rgba(70,60,60,.75)'; g.shadowBlur = 13; g.shadowOffsetX = m * 3; g.shadowOffsetY = 5; g.fillStyle = '#f8f6ef'; g.fill(); g.restore(); poly(P, m); g.strokeStyle = 'rgba(255,255,255,.95)'; g.lineWidth = 2.2; g.stroke(); }
  // 折り目（谷と山）
  const cr = (a, b) => { line(a, b, 5, 'rgba(120,112,120,.22)'); line([a[0] + .0012, a[1]], [b[0] + .0012, b[1]], 2, 'rgba(255,255,255,.9)'); line(a, b, 1.4, 'rgba(110,100,105,.5)'); }; if (k !== 'wide') { cr([s.n0, zn], [s.hs * .52, s.L / 2]); } else { cr([.006, zn + .064], [.06, s.L / 2]); cr([.0, zn + .02], [.13, zn + .022]); } cr([.0045, zn + .01], [.0045, s.L / 2]);
  // 子どもの色えんぴつの絵
  const W = s.hs, q = k === 'narrow' ? 27 : 42, pencil = (c, w, f) => { g.strokeStyle = c; g.lineCap = g.lineJoin = 'round'; for (let t = 0; t < 4; t++) { g.save(); g.translate((r() - .5) * 3.4, (r() - .5) * 3.4); g.globalAlpha = .32 + r() * .16; g.lineWidth = w * (.55 + r() * .6); g.beginPath(); f(g); g.stroke(); g.restore(); } };
  // 花：まるい花びら5まい・くき・葉。ぬりは、ななめのかすれた線
  { const u = X(W * .62), v = Z(s.L / 2 - (k === 'wide' ? .046 : .044)), P = [...Array(5)].map((_, i) => [u + Math.cos(i * 1.2566 - 1.3) * q * .62, v + Math.sin(i * 1.2566 - 1.3) * q * .62]); pencil('#5fa055', 4, g => { g.moveTo(u + 2, v + q * .5); g.quadraticCurveTo(u + q * .2, v + q * 1.1, u - 3, v + q * 1.75); }); pencil('#5fa055', 3, g => { g.moveTo(u, v + q * 1.45); g.quadraticCurveTo(u + q * .5, v + q * .85, u + q * .85, v + q * 1.05); g.quadraticCurveTo(u + q * .5, v + q * 1.5, u, v + q * 1.45); }); for (const [a, b] of P) { pencil('#ee93b4', 3.4, g => g.ellipse(a, b, q * .4, q * .38, 0, 0, 6.6)); pencil('#f3a9c4', 2.6, g => { for (let i = -3; i <= 3; i++) { const h = Math.sqrt(1 - (i / 3.6) ** 2) * q * .34; g.moveTo(a + i * q * .1 - h * .5, b + h * .8); g.lineTo(a + i * q * .1 + h * .5, b - h * .8); } }); } pencil('#efb23c', 4, g => { for (let a = 0; a < 15; a += .5) g.lineTo(u + Math.cos(a) * a * q * .017, v + Math.sin(a) * a * q * .017); }); }
  // 「とべ」：子どもの手書き
  { const h = q * .92, v = Z(s.L / 2 - (k === 'wide' ? .034 : .032)), u = X(-W * (k === 'narrow' ? .72 : .74)), T = (a, b) => [u + a * h, v + b * h + a * 3]; pencil('#3f86c8', 5, g => { g.moveTo(...T(-.26, -.58)); g.quadraticCurveTo(...T(-.24, -.3), ...T(-.08, -.08)); g.moveTo(...T(.42, -.36)); g.bezierCurveTo(...T(-.1, -.12), ...T(-.56, .1), ...T(-.42, .36)); g.bezierCurveTo(...T(-.34, .6), ...T(.12, .6), ...T(.46, .5)); }); pencil('#3f86c8', 5, g => { g.moveTo(...T(.72, .16)); g.quadraticCurveTo(...T(.98, -.12), ...T(1.1, -.2)); g.quadraticCurveTo(...T(1.24, -.18), ...T(1.88, .38)); for (const [a, b] of [[1.5, -.42], [1.74, -.54]]) { g.moveTo(...T(a, b)); g.lineTo(...T(a + .11, b + .2)); } }); }
  g.globalAlpha = 1;
  // えんぴつの線のかすれ
  g.globalCompositeOperation = 'lighter'; for (let i = 0; i < 26000; i++) { g.fillStyle = `rgba(247,245,238,${r() * .3})`; g.fillRect(r() * n, r() * n, 1 + r() * 2, 1); } g.globalCompositeOperation = 'source-over';
  // すけ方：紙が重なるほど、光を通さない（別の絵）
  const c2 = document.createElement('canvas'); c2.width = c2.height = 512; const h = c2.getContext('2d'); h.scale(.5, .5); h.fillStyle = '#fff'; h.fillRect(0, 0, n, n); for (const P of F) for (const m of [-1, 1]) { h.beginPath(); P.forEach(([x, z], i) => i ? h.lineTo(X(x * m), Z(z)) : h.moveTo(X(x * m), Z(z))); h.fillStyle = 'rgba(0,0,0,.42)'; h.fill(); }
  const mk = (q, cs) => { const t = new THREE.CanvasTexture(q); t.flipY = false; t.anisotropy = 8; t.colorSpace = cs; return t; }; return [mk(cv, THREE.SRGBColorSpace), mk(c2, THREE.NoColorSpace)];
}
function geo(k) {
  const s = SHAPE[k], z0 = -s.L / 2, z1 = s.L / 2, P = [], N = [], T = [], F = [], I = [];
  const LE = x => x <= s.n0 ? z0 : z0 + (s.le - z0) * Math.pow((x - s.n0) / (s.hs - s.n0), k === 'wide' ? .82 : 1), TE = x => z1 + s.te * (x / s.hs), r = 7;
  const Y = (x, z) => { const q = x / s.hs, v = clamp((z - z0) / s.L), le = LE(x), c = clamp((z - le) / Math.max(.004, TE(x) - le)); return x * Math.tan(s.di) + s.cam * Math.sin(c * Math.PI) * (1 - q * .4) + .0042 * Math.pow(clamp((c - .86) / .14), 2) * (.4 + .6 * q) + (fbm(x * 26 + 3, z * 22 + k.length, r, 2) - .4) * .0036 * q - .0016 * (1 - v) * q; };
  const grid = (nu, nv, f, uvf, fl) => { const o = P.length / 3; for (let j = 0; j <= nv; j++) for (let i = 0; i <= nu; i++) { const p = f(i / nu, j / nv); P.push(...p); const u = uvf ? uvf(p) : [p[0] / TX + .5, p[2] / TX + .5]; T.push(...u); F.push(...fl(p)); } for (let j = 0; j < nv; j++) for (let i = 0; i < nu; i++) { const a = o + j * (nu + 1) + i, b = a + nu + 1; I.push(a, b, a + 1, a + 1, b, b + 1); } };
  const fw = p => { const q = Math.abs(p[0]) / s.hs, c = clamp((p[2] - LE(Math.abs(p[0]))) / Math.max(.01, TE(Math.abs(p[0])) - LE(Math.abs(p[0])))); return [q * q * (.25 + .75 * c), q * q]; }, slot = z => .0012 + .0052 * clamp((z - z0) / s.L);
  for (const m of [1, -1]) {
    const f = (u, v) => { const x = Math.pow(u, .92) * s.hs, a = LE(x), z = lerp(a, TE(x), v), xx = x + slot(z) * (1 - u); return [xx * m, Y(x, z), z]; }; grid(16, 14, m > 0 ? f : (u, v) => f(1 - u, v), null, fw);
    // 重なった紙（うすい厚みで浮かせる）
    s.fl.forEach(([l, w], n) => { const up = .0008 * (n + 1), g = (u, v) => { const z = z0 + l * v, W = k === 'wide' ? lerp(s.n0, w, Math.min(1, v / .82)) : lerp(s.n0, w, v), x = Math.min(u * W, s.hs); return [(x + slot(z) * (1 - u)) * m, Y(x, Math.max(z, LE(x))) + up * (1 - .8 * (1 - v)), Math.max(z, LE(x) + .0004)]; }; grid(8, 12, m > 0 ? g : (u, v) => g(1 - u, v), null, fw); });
    // 胴：下へ折りこんだ2まいの紙
    const dep = z => { const v = clamp((z - z0) / s.L); return s.d * (k === 'wide' ? smooth(0, .3, v) * (1 - .1 * v) : Math.min(1, v / .3 * (1 - .18 * v)) * (1 - .12 * v)); }; const b = (u, v) => { const z = lerp(z0 + .002, z1 - .002 * u, v); return [slot(z) * (1 - u) * m * (1 + .3 * Math.sin(u * 3.14)), lerp(Y(0, z), -dep(z), u), z]; }; grid(5, 14, m < 0 ? b : (u, v) => b(1 - u, v), p => [.5 + (p[1] - .02) / TX * m, p[2] / TX + .5], () => [0, 0]);
  }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(T, 2)); g.setAttribute('fw', new THREE.Float32BufferAttribute(F, 2)); g.setIndex(I); g.computeVertexNormals();
  // 前のふち（何回も折ってあつい所）
  const ed = [-1, 1].map(m => [tube([0, .25, .5, .75, 1].map(u => { const x = lerp(s.n0, s.hs, u), z = LE(x); return [x * m, Y(x, z) + .0004, z + .0006]; }), q => .0011 * (1 - .55 * q), { seg: 18, rad: 6 }), null]); if (s.n0 > .004) ed.push([tube([[-s.n0, Y(s.n0, z0), z0], [0, Y(0, z0) + .0003, z0 - .0004], [s.n0, Y(s.n0, z0), z0]], .0014, { seg: 10, rad: 6 }), null]); const e = merge(ed), ep = e.attributes.position, eu = [], ef = []; for (let i = 0; i < ep.count; i++) { eu.push(ep.getX(i) / TX + .5, ep.getZ(i) / TX + .5); const q = Math.abs(ep.getX(i)) / s.hs; ef.push(q * q * .25, q * q); } e.setAttribute('uv', new THREE.Float32BufferAttribute(eu, 2)); e.setAttribute('fw', new THREE.Float32BufferAttribute(ef, 2)); e.deleteAttribute('color');
  // つばさの広さ（片側ずつ数えて2倍）
  let S = 0; const M = 60; for (let i = 0; i < M; i++) { const x = (i + .5) / M * s.hs; S += (TE(x) - LE(x)) * s.hs / M * 2; } return { g, e, S, b: s.hs * 2 };
}
export class Paper {
  constructor(c) {
    this.c = c; this.root = new THREE.Group(); this.U = { pt: { value: 0 }, pA: { value: 0 }, pB: { value: 0 }, sC: { value: V3() }, tT: { value: null }, tP: { value: patTex(c.r, 'paper') }, tF: { value: patTex(c.r, 'fabric') } }; const U = this.U, DEC = 'float sg=sign(position.x),fa=pA*fw.x*(sin(pt*61.+position.z*46.+sg*1.7)+.6*sin(pt*97.+position.z*83.-sg))*.0052,be=pB*fw.y;', VX = (s, dep) => { Object.assign(s.uniforms, U); s.vertexShader = 'attribute vec2 fw;uniform float pt,pA,pB;varying vec2 vPu;\n' + s.vertexShader.replace('#include <beginnormal_vertex>', `#include <beginnormal_vertex>\n${DEC}objectNormal.x-=sg*(be*9.+fa*22.)*.9;objectNormal.z-=pA*fw.x*cos(pt*61.+position.z*46.+sg*1.7)*.2;`).replace('#include <begin_vertex>', '#include <begin_vertex>\n' + (dep ? DEC : '') + 'vPu=uv;transformed.y+=fa+be;'); };
    this.mat = onMat(new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: .66, side: THREE.DoubleSide, envMapIntensity: 1.5 }), 'kamipaper', s => { VX(s); s.fragmentShader = 'uniform sampler2D tT,tP,tF;uniform vec3 sC;varying vec2 vPu;\n' + s.fragmentShader.replace('#include <map_fragment>', `vec4 pm=texture2D(map,vPu);vec4 fb=texture2D(tP,vPu*3.1),f2=texture2D(tP,vPu*7.7+.3);float ff=gl_FrontFacing?1.:0.;vec3 wh=vec3(.93,.915,.86);float lum=dot(pm.rgb,vec3(.33));vec3 al=mix(wh*mix(1.,lum/.9,.6),pm.rgb,mix(.12,1.,ff));diffuseColor.rgb*=al*(.93+.07*fb.w)*(.965+.07*fb.z);float thk=texture2D(tT,vPu).r;`).replace('#include <normal_fragment_maps>', '#include <normal_fragment_maps>\nnormal=normalize(normal+vec3((fb.xy-.5)*.5+(f2.xy-.5)*.35,0.));').replace('#include <emissivemap_fragment>', `float bk=max(dot(-normal,fgS.xyz),0.),fw2=pow(max(dot(normalize(vFgV),fgS.xyz),0.),5.);float tr=mix(.2,1.,thk)*(.72+.5*fb.z);totalEmissiveRadiance+=diffuseColor.rgb*vec3(1.,.9,.7)*sC*tr*(bk*.34+fw2*.16+.045);`); }); this.mat.map = new THREE.Texture(); this.dm = onMat(new THREE.MeshDepthMaterial({ depthPacking: THREE.RGBADepthPacking, side: THREE.DoubleSide }), 'kamipaperd', s => { VX(s, 1); });
    this.sets = {}; this.body = new THREE.Mesh(new THREE.BufferGeometry(), this.mat); this.edge = new THREE.Mesh(new THREE.BufferGeometry(), this.mat); for (const o of [this.body, this.edge]) { o.castShadow = o === this.body; o.receiveShadow = false; o.customDepthMaterial = this.dm; o.frustumCulled = false; this.root.add(o); } c.scene.add(this.root); c.pre.push(() => { U.pt.value = c.t; const s = c.sunL; if (s) U.sC.value.set(s.color.r, s.color.g, s.color.b).multiplyScalar(s.intensity * this.lit); }); this.lit = 1;
  }
  fold(k) { const q = this.sets[k] ||= { ...geo(k), tx: paperTex(k) }; this.k = k; this.body.geometry = q.g; this.edge.geometry = q.e; this.mat.map = q.tx[0]; this.U.tT.value = q.tx[1]; return q; }
}
export const areas = () => Object.fromEntries(Object.keys(SHAPE).map(k => { const q = geo(k); return [k, [q.b, q.S]]; }));
