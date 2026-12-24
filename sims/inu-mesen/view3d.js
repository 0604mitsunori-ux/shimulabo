// 犬の目線で過ごす：主役の3D（家の中 → 道 → 公園がつながった場面を、人の目／犬の目で歩く）
// 数字（目の高さ・色の計算・ぼやけ・見える広さ・においのうすまり方）は index.html の window.IM が持つ。ここは絵だけ。
// 長さの単位はメートル（実寸）。進む向きは -z。描く順：①場面を中間の絵に描く ②目の計算（色・ぼかし・明るさ）をかけて画面へ ③におい ④見える広さの帯
import { THREE, createView } from '../../assets/three/sim3d.js';
import { ease, lerp, clamp } from '../../assets/three/anim3d.js';
import { person } from '../../assets/three/kit3d.js';

const IM = window.IM, $ = id => document.getElementById(id), REDUCE = IM.reduce;
const el = $('view3d'), narrow = matchMedia('(max-width:640px)').matches;
el.addEventListener('wheel', e => e.stopImmediatePropagation(), { capture: true });   // ページの縦スクロールを止めない
const v = createView(el, { views: { a: { tgt: [0, 0, 0], dist: 1, th: 0, ph: 0 } }, bg: 0x9cc4e2, near: 0.04, far: 420, shadows: true });
const { scene, renderer, camera } = v, V3 = (x, y, z) => new THREE.Vector3(x, y, z);
const sm = (a, b, x) => { const k = clamp((x - a) / (b - a)); return k * k * (3 - 2 * k); };
let seed = 11; const rnd = () => { seed = (seed * 16807) % 2147483647; return seed / 2147483647; };
scene.fog = new THREE.Fog(0xa9cbe2, 26, 120); scene.background = null;

// ================= 部品 =================
const NOISE = `float nh(vec3 p){p=fract(p*.1031);p+=dot(p,p.zyx+31.32);return fract((p.x+p.y)*p.z);}
float nn(vec3 p){vec3 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(mix(nh(i),nh(i+vec3(1,0,0)),f.x),mix(nh(i+vec3(0,1,0)),nh(i+vec3(1,1,0)),f.x),f.y),mix(mix(nh(i+vec3(0,0,1)),nh(i+vec3(1,0,1)),f.x),mix(nh(i+vec3(0,1,1)),nh(i+vec3(1,1,1)),f.x),f.y),f.z);}`;
const UT = { value: 0 };
// 色つきの頂点＋細かいむら（布・木・葉のざらつき）
function texMat({ rough = .82, amp = .16, scale = 26, sway = 0, side = THREE.FrontSide, emissive = 0 } = {}) {
  const m = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: rough, side });
  m.onBeforeCompile = s => {
    s.uniforms.uT = UT;
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vWP;uniform float uT;').replace('#include <begin_vertex>', `#include <begin_vertex>
    ${sway ? `#ifdef USE_INSTANCING\n float ph0=instanceMatrix[3].x*1.7+instanceMatrix[3].z*1.3;transformed.x+=sin(uT*1.6+ph0)*position.y*${sway.toFixed(3)};transformed.z+=cos(uT*1.2+ph0)*position.y*${(sway * .6).toFixed(3)};\n#endif` : ''}
    vec4 wq=vec4(transformed,1.);\n#ifdef USE_INSTANCING\n wq=instanceMatrix*wq;\n#endif\n vWP=(modelMatrix*wq).xyz;`);
    s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>\nvarying vec3 vWP;\n${NOISE}`).replace('#include <color_fragment>', `#include <color_fragment>\n diffuseColor.rgb*=1.+${amp.toFixed(3)}*(nn(vWP*${scale.toFixed(1)})+.6*nn(vWP*${(scale * 3.1).toFixed(1)})-.8);`);
  };
  m.customProgramCacheKey = () => 'tx' + [amp, scale, sway].join();
  return m;
}
const MAT = texMat(), LEAF = texMat({ rough: .95, amp: .95, scale: 11, sway: .012 }), FUR = texMat({ rough: .95, amp: .22, scale: 60 });
// 形をためて1つにまとめる（描く回数をへらす）
class Batch {
  constructor() { this.p = []; this.n = []; this.c = []; this.i = []; }
  add(geo, color, x = 0, y = 0, z = 0, { ry = 0, rx = 0, rz = 0, s = 1, grad = 0 } = {}) {
    const m = new THREE.Matrix4().compose(V3(x, y, z), new THREE.Quaternion().setFromEuler(new THREE.Euler(rx, ry, rz, 'YXZ')), Array.isArray(s) ? V3(...s) : V3(s, s, s)), nm = new THREE.Matrix3().getNormalMatrix(m);
    const P = geo.attributes.position, N = geo.attributes.normal, C = geo.attributes.color, b = this.p.length / 3, a = V3(), c = new THREE.Color(color);
    for (let i = 0; i < P.count; i++) { a.fromBufferAttribute(P, i).applyMatrix4(m); this.p.push(a.x, a.y, a.z); a.fromBufferAttribute(N, i).applyMatrix3(nm).normalize(); this.n.push(a.x, a.y, a.z); const g = 1 + grad * (N.getY(i) * .5); if (C) this.c.push(C.getX(i), C.getY(i), C.getZ(i)); else this.c.push(c.r * g, c.g * g, c.b * g); }
    if (geo.index) for (let i = 0; i < geo.index.count; i++) this.i.push(b + geo.index.getX(i)); else for (let i = 0; i < P.count; i++) this.i.push(b + i);
    return this;
  }
  geo() { const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(this.p, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(this.n, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(this.c, 3)); g.setIndex(this.i); return g; }
  mesh(mat = MAT, parent = scene) { const m = new THREE.Mesh(this.geo(), mat); m.castShadow = m.receiveShadow = true; parent.add(m); return m; }
}
const box = (w, h, d) => new THREE.BoxGeometry(w, h, d), cyl = (a, b, h, n = 18) => new THREE.CylinderGeometry(a, b, h, n), sph = (r, n = 18) => new THREE.SphereGeometry(r, n, Math.round(n * .7));
const RB = {}; function rb(w, h, d, r = .04) { const k = [w, h, d, r].join(); if (RB[k]) return RB[k]; r = Math.min(r, w / 2.05, h / 2.05, d / 2.05); const sml = r < .045, s = new THREE.Shape(), x = w / 2 - r, y = h / 2 - r; s.absarc(x, y, r, 0, Math.PI / 2); s.absarc(-x, y, r, Math.PI / 2, Math.PI); s.absarc(-x, -y, r, Math.PI, Math.PI * 1.5); s.absarc(x, -y, r, Math.PI * 1.5, Math.PI * 2); const g = new THREE.ExtrudeGeometry(s, { depth: d - r * 1.2, bevelEnabled: true, bevelThickness: r * .6, bevelSize: r * .5, bevelOffset: -r * .5, bevelSegments: sml ? 1 : 2, curveSegments: sml ? 2 : 3 }); g.translate(0, 0, -(d - r * 1.2) / 2); return RB[k] = g; }
// なめらかにつながった形（動物）：太さの変わる棒を溶かし合わせて、表面の網を作る
function melt(prims, { cell = .014, k = .035, col }) {
  let lo = [9, 9, 9], hi = [-9, -9, -9]; for (const q of prims) for (let i = 0; i < 3; i++) { lo[i] = Math.min(lo[i], q[i] - q[6], q[i + 3] - q[7]); hi[i] = Math.max(hi[i], q[i] + q[6], q[i + 3] + q[7]); }
  lo = lo.map(x => x - cell * 2.5); const N = hi.map((x, i) => Math.ceil((x + cell * 2.5 - lo[i]) / cell) + 1), [X, Y, Z] = N;
  const F = (x, y, z) => { let d = 9; for (const q of prims) { const bx = q[3] - q[0], by = q[4] - q[1], bz = q[5] - q[2], px = x - q[0], py = y - q[1], pz = z - q[2], L = bx * bx + by * by + bz * bz, t = L ? clamp((px * bx + py * by + pz * bz) / L) : 0, dx = px - bx * t, dy = py - by * t, dz = pz - bz * t, e = Math.sqrt(dx * dx + dy * dy + dz * dz) - lerp(q[6], q[7], t), h = Math.max(k - Math.abs(d - e), 0) / k; d = Math.min(d, e) - h * h * k * .25; } return d; };
  const D = new Float32Array(X * Y * Z), id = (i, j, l) => i + X * (j + Y * l); for (let l = 0; l < Z; l++) for (let j = 0; j < Y; j++) for (let i = 0; i < X; i++) D[id(i, j, l)] = F(lo[0] + i * cell, lo[1] + j * cell, lo[2] + l * cell);
  const map = new Int32Array(X * Y * Z).fill(-1), P = [], C = [], NN = [], I = [], E = [[0, 1], [2, 3], [4, 5], [6, 7], [0, 2], [1, 3], [4, 6], [5, 7], [0, 4], [1, 5], [2, 6], [3, 7]], c = new THREE.Color();
  const gr = (x, y, z) => { const e = cell * .5, a = F(x + e, y, z) - F(x - e, y, z), b = F(x, y + e, z) - F(x, y - e, z), g = F(x, y, z + e) - F(x, y, z - e), l = Math.hypot(a, b, g) || 1; return [a / l, b / l, g / l]; };
  for (let l = 0; l < Z - 1; l++) for (let j = 0; j < Y - 1; j++) for (let i = 0; i < X - 1; i++) {
    const w = []; let m = 0; for (let q = 0; q < 8; q++) { w[q] = D[id(i + (q & 1), j + (q >> 1 & 1), l + (q >> 2))]; if (w[q] < 0) m++; } if (!m || m === 8) continue;
    let x = 0, y = 0, z = 0, n = 0; for (const [a, b] of E) if ((w[a] < 0) !== (w[b] < 0)) { const t = w[a] / (w[a] - w[b]); x += lerp(a & 1, b & 1, t); y += lerp(a >> 1 & 1, b >> 1 & 1, t); z += lerp(a >> 2, b >> 2, t); n++; }
    x = lo[0] + (i + x / n) * cell; y = lo[1] + (j + y / n) * cell; z = lo[2] + (l + z / n) * cell; const g = gr(x, y, z), d = F(x, y, z); x -= g[0] * d; y -= g[1] * d; z -= g[2] * d;
    map[id(i, j, l)] = P.length / 3; P.push(x, y, z); NN.push(...g); c.set(col(x, y, z, g)); C.push(c.r, c.g, c.b);
  }
  const quad = (a, b, d, e, f) => { if (a < 0 || b < 0 || d < 0 || e < 0) return; f ? I.push(a, b, d, a, d, e) : I.push(a, d, b, a, e, d); };
  for (let l = 1; l < Z - 1; l++) for (let j = 1; j < Y - 1; j++) for (let i = 1; i < X - 1; i++) { const s = D[id(i, j, l)] < 0;
    if (s !== D[id(i + 1, j, l)] < 0) quad(map[id(i, j - 1, l - 1)], map[id(i, j, l - 1)], map[id(i, j, l)], map[id(i, j - 1, l)], s);
    if (s !== D[id(i, j + 1, l)] < 0) quad(map[id(i - 1, j, l - 1)], map[id(i - 1, j, l)], map[id(i, j, l)], map[id(i, j, l - 1)], s);
    if (s !== D[id(i, j, l + 1)] < 0) quad(map[id(i - 1, j - 1, l)], map[id(i, j - 1, l)], map[id(i, j, l)], map[id(i - 1, j, l)], s); }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(NN, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(C, 3)); g.setIndex(I); return g;
}
const mk = (g, geo, m, x = 0, y = 0, z = 0) => { const a = new THREE.Mesh(geo, typeof m === 'number' ? new THREE.MeshStandardMaterial({ color: m, roughness: .5 }) : m); a.position.set(x, y, z); a.castShadow = a.receiveShadow = true; g.add(a); return a; };
// 犬（顔は +z 向き・目の高さ 53cm の形。大きさは scale で変える）
function dog({ base = 0xc27a35, cream = 0xf7ecd9, collar = 0xd6352b } = {}) {
  const g = new THREE.Group(), P = {}, mix = (a, b, k) => new THREE.Color(a).lerp(new THREE.Color(b), k);
  const body = melt([[0, .395, -.2, 0, .41, .12, .1, .118], [0, .37, .13, 0, .42, .17, .1, .09], [0, .43, .15, 0, .54, .255, .08, .066], [0, .565, .285, 0, .56, .3, .077, .07], [-.035, .53, .31, .035, .53, .31, .042, .042], [0, .54, .34, 0, .531, .425, .042, .029], [-.06, .38, -.2, .06, .38, -.2, .085, .085]], { cell: .018, k: .06, col: (x, y, z, n) => mix(base, cream, Math.max(sm(.12, -.5, n[1]) * sm(.62, .5, y + (z < .2 ? .1 : 0)), sm(.35, .39, z) * sm(.572, .548, y), sm(.1, .2, z) * sm(.47, .4, y) * sm(0, .5, n[2]), sm(.33, .35, z) * sm(.585, .592, y) * sm(.045, .03, Math.abs(Math.abs(x) - .032)) * .9)) });
  P.body = mk(g, body, FUR); const ear = s => { const e = mk(g, melt([[.05 * s, .615, .285, .064 * s, .69, .272, .032, .008], [.03 * s, .625, .285, .06 * s, .685, .273, .022, .006]], { cell: .009, k: .02, col: (x, y, z, n) => mix(base, 0xe9b9a2, sm(.35, .8, n[2]) * .85) }), FUR); return e; }; P.ears = [ear(-1), ear(1)];
  for (const s of [-1, 1]) { mk(g, sph(.0125, 14), new THREE.MeshStandardMaterial({ color: 0x1b120c, roughness: .08 }), s * .034, .577, .357); const h = mk(g, sph(.004, 8), new THREE.MeshBasicMaterial({ color: 0xffffff }), s * .034 - .004, .583, .368); h.castShadow = false; }
  const ns = mk(g, sph(.019, 16), new THREE.MeshStandardMaterial({ color: 0x17120f, roughness: .25 }), 0, .543, .453); ns.scale.set(1.15, .82, .8); mk(g, box(.034, .004, .03), 0x3a241b, 0, .514, .438);
  const tg = mk(g, sph(.016, 12), 0xe58a92, 0, .505, .43); tg.scale.set(1, .35, 1.5); P.tongue = tg;
  const co = mk(g, new THREE.TorusGeometry(.079, .0105, 8, 30), new THREE.MeshStandardMaterial({ color: collar, roughness: .45 }), 0, .487, .207); co.rotation.x = .82; mk(g, sph(.014, 10), new THREE.MeshStandardMaterial({ color: 0xf0c24a, metalness: .6, roughness: .3 }), 0, .425, .268);
  const legC = (x, y) => mix(base, cream, sm(.2, .07, y)), leg = (x, z, pr) => { const q = new THREE.Group(); q.position.set(x, .38, z); g.add(q); mk(q, melt(pr, { cell: .018, k: .02, col: (a, b) => legC(a, b + .38) }), FUR); return q; };
  const fr = [[0, 0, 0, 0, -.18, 0, .05, .031], [0, -.18, 0, 0, -.34, .006, .031, .027], [0, -.356, .01, 0, -.358, .045, .027, .022]], hd = [[0, 0, 0, 0, -.14, .035, .075, .048], [0, -.14, .035, 0, -.24, -.06, .042, .028], [0, -.24, -.06, 0, -.345, -.04, .027, .025], [0, -.357, -.035, 0, -.358, .005, .026, .021]];
  P.legs = [leg(-.067, .13, fr), leg(.067, .13, fr), leg(-.072, -.19, hd), leg(.072, -.19, hd)];
  P.tail = new THREE.Group(); P.tail.position.set(0, .455, -.265); g.add(P.tail); mk(P.tail, melt([[0, 0, 0, 0, .09, -.05, .033, .04], [0, .09, -.05, 0, .155, 0, .04, .04], [0, .155, 0, 0, .13, .06, .038, .022]], { cell: .012, k: .03, col: (x, y, z, n) => mix(base, cream, sm(.02, .07, z) + sm(.6, 1, -n[2]) * .0) }), FUR);
  g.userData.walk = (t, a = .5) => { const s = Math.sin(t) * a; P.legs[0].rotation.x = s; P.legs[1].rotation.x = -s; P.legs[2].rotation.x = -s; P.legs[3].rotation.x = s; g.userData.lift = Math.abs(Math.cos(t)) * .012 * a * 2; };
  g.userData.wag = (t, a = .5) => { P.tail.rotation.z = Math.sin(t) * a; }; g.userData.part = P; return g;
}
function cat() {
  const g = new THREE.Group(), base = 0x8e8a86, st = 0x5c5854, mix = (a, b, k) => new THREE.Color(a).lerp(new THREE.Color(b), k);
  mk(g, melt([[0, .1, -.05, 0, .13, .02, .085, .07], [0, .15, .02, 0, .25, .05, .06, .04], [0, .305, .06, 0, .3, .065, .056, .052], [0, .285, .1, 0, .283, .112, .024, .02], [-.036, .345, .055, -.044, .385, .05, .02, .005], [.036, .345, .055, .044, .385, .05, .02, .005], [-.03, .13, .06, -.03, .02, .085, .028, .02], [.03, .13, .06, .03, .02, .085, .028, .02], [-.05, .04, -.02, -.06, .03, .04, .04, .024], [.05, .04, -.02, .06, .03, .04, .04, .024], [.03, .03, -.12, .12, .025, -.06, .018, .016], [.12, .025, -.06, .12, .025, .04, .016, .012]], { cell: .0145, k: .025, col: (x, y, z, n) => mix(mix(base, st, sm(.2, .7, Math.sin(y * 95 + Math.abs(x) * 14)) * sm(.05, -.4, n[2] - .4)), 0xf3eee6, sm(.3, .8, n[2]) * sm(.27, .22, y)) }), FUR);
  for (const s of [-1, 1]) { const e = mk(g, sph(.0115, 12), new THREE.MeshStandardMaterial({ color: 0xc9d44a, roughness: .1 }), s * .021, .312, .107); e.scale.z = .6; const q = mk(g, sph(.007, 8), 0x101010, s * .021, .312, .1125); q.scale.x = .5; }
  mk(g, sph(.0065, 8), 0xd98a8a, 0, .293, .131); return g;
}

// ================= 空と光 =================
const SK = { night: { value: 0 }, dusk: { value: 0 }, sun: { value: V3(-.6, .7, .2) }, uT: UT };
const sky = new THREE.Mesh(new THREE.SphereGeometry(300, 32, 20), new THREE.ShaderMaterial({ side: THREE.BackSide, depthWrite: false, fog: false, uniforms: SK, vertexShader: 'varying vec3 d;void main(){d=normalize(position);gl_Position=projectionMatrix*mat4(mat3(modelViewMatrix))*vec4(position,1.);}', fragmentShader: `varying vec3 d;uniform float night,dusk,uT;uniform vec3 sun;${NOISE}
  void main(){vec3 D=normalize(d);float h=clamp(D.y,0.,1.);vec3 c=mix(vec3(.62,.8,.92),vec3(.13,.34,.72),pow(h,.55));c=mix(c,mix(vec3(1.25,.55,.22),vec3(.28,.3,.55),pow(h,.45)),dusk);
  vec2 q=D.xz/(D.y+.16);float f=nn(vec3(q*1.1+uT*.006,1.))*.55+nn(vec3(q*2.7+uT*.01,4.))*.3+nn(vec3(q*6.3,7.))*.15;float cl=smoothstep(.5,.78,f)*smoothstep(.02,.2,D.y);c=mix(c,mix(vec3(1.05),vec3(1.2,.72,.55),dusk),cl*.85);
  float s=max(0.,dot(D,normalize(sun)));c+=vec3(1.,.85,.6)*(pow(s,700.)*6.+pow(s,12.)*.16)*(1.-night);
  vec3 nc=mix(vec3(.012,.02,.045),vec3(.004,.007,.02),h);vec3 g=floor(D*150.);float st=step(.9972,nh(g))*smoothstep(.04,.3,D.y);nc+=st*.35;c=mix(c,nc,night);gl_FragColor=vec4(c,1.);}` }));
sky.renderOrder = -1; sky.frustumCulled = false; scene.add(sky);
v.sun.shadow.bias = -.0006; v.sun.shadow.normalBias = .03; { const c = v.sun.shadow.camera; c.left = c.bottom = -11; c.right = c.top = 11; c.near = 1; c.far = 80; }
const room = new THREE.PointLight(0xfff0d8, 5, 12, 1.5); room.position.set(-.2, 1.9, 6.6); scene.add(room);
const lampL = new THREE.PointLight(0xffd9a0, 0, 16, 1.6); lampL.position.set(3.1, 3.3, -14.5); scene.add(lampL);

// ================= 家の中（x -3.2〜3.2、z 2.5〜10） =================
const WALL = 0xf1e9db, WOOD = 0xb98a58, DARK = 0x7c5837;
function plankTex() { const c = document.createElement('canvas'); c.width = c.height = 1024; const g = c.getContext('2d'); for (let i = 0; i < 8; i++) { let y = -rnd() * 500; while (y < 1024) { const h = 380 + rnd() * 300, l = 52 + rnd() * 10; g.fillStyle = `hsl(${29 + rnd() * 5},${42 + rnd() * 8}%,${l}%)`; g.fillRect(i * 128, y, 128, h); g.strokeStyle = 'rgba(90,55,25,.13)'; g.lineWidth = 1.6; for (let k = 0; k < 15; k++) { const x = i * 128 + 6 + rnd() * 116; g.beginPath(); g.moveTo(x, y); g.bezierCurveTo(x + rnd() * 12 - 6, y + h * .3, x + rnd() * 12 - 6, y + h * .6, x + rnd() * 8 - 4, y + h); g.stroke(); } g.fillStyle = 'rgba(60,35,15,.55)'; g.fillRect(i * 128, y + h - 2, 128, 2.5); y += h; } g.fillStyle = 'rgba(60,35,15,.5)'; g.fillRect(i * 128, 0, 2.5, 1024); } const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = 8; return t; }
const plane = (w, d, m, x, y, z) => { const p = new THREE.Mesh(new THREE.PlaneGeometry(w, d), m); p.rotation.x = -Math.PI / 2; p.position.set(x, y, z); p.receiveShadow = true; scene.add(p); return p; };
{ const t = plankTex(); t.repeat.set(5.6, 6.2); plane(6.4, 6.2, new THREE.MeshStandardMaterial({ map: t, roughness: .42 }), 0, 0, 6.9); }
const H = new Batch(), WB = new Batch();
// 壁（窓とドアの穴をあける）・天井・巾木
const wall = (w, h, d, x, y, z, c = WALL) => WB.add(box(w, h, d), c, x, y, z);
wall(.12, .62, 7.5, -3.26, .31, 6.25); wall(.12, .4, 7.5, -3.26, 2.3, 6.25); wall(.12, 1.5, 2.1, -3.26, 1.35, 3.55); wall(.12, 1.5, 2.6, -3.26, 1.35, 8.7);
wall(.12, 2.5, 7.5, 3.26, 1.25, 6.25); wall(6.5, 2.5, .12, 0, 1.25, 10.06); wall(4.2, 2.5, .12, -1.1, 1.25, 2.44); wall(1.15, 2.5, .12, 2.65, 1.25, 2.44); wall(1.1, .42, .12, 1.55, 2.29, 2.44); wall(6.7, .1, 7.8, 0, 2.52, 6.25, 0xf6f2ea);
for (const [w, d, x, z] of [[.03, 7.5, -3.19, 6.25], [.03, 7.5, 3.19, 6.25], [6.4, .03, 0, 9.98], [4.1, .03, -1.1, 2.52]]) H.add(box(w, .08, d), 0xd9c9ae, x, .04, z);
// 窓わく・カーテン
for (const x of [1.0, 2.1]) H.add(box(.07, 2.12, .17), 0x6a4427, x, 1.06, 2.45); H.add(box(1.17, .07, .17), 0x6a4427, 1.55, 2.1, 2.45);
for (const y of [.62, 2.1]) H.add(box(.16, .05, 2.86), 0xfafafa, -3.24, y, 6.0); for (const z of [4.6, 6.0, 7.4]) H.add(box(.1, 1.5, .05), 0xfafafa, -3.25, 1.36, z);
for (const [z0, n] of [[4.5, 6], [6.95, 6]]) for (let i = 0; i < n; i++) H.add(cyl(.055, .06, 1.75, 8), i % 2 ? 0x8fb6b0 : 0x9fc4bd, -3.1 + (i % 2) * .03, 1.27, z0 + i * .095); H.add(cyl(.018, .018, 3.4, 8), DARK, -3.1, 2.17, 6, { rx: Math.PI / 2 });
// ソファ（窓の下）
const SO = 0x6f8f9b; H.add(rb(1.0, .24, 2.1, .08), SO, -2.55, .24, 5.9); H.add(rb(.28, .62, 2.1, .1), SO, -2.98, .5, 5.9); for (const z of [4.82, 6.98]) H.add(rb(1.0, .5, .22, .09), 0x64828e, -2.55, .33, z); for (const z of [5.4, 6.4]) H.add(rb(.72, .16, .92, .07), 0x7d9dab, -2.42, .42, z); H.add(rb(.14, .4, .42, .06), 0xe0a23c, -2.66, .64, 5.18, { rz: -.25 }); H.add(rb(.14, .38, .4, .06), 0xc9574a, -2.68, .63, 6.6, { rz: -.28, ry: .15 }); for (const x of [-2.12, -2.95]) for (const z of [4.9, 6.9]) H.add(cyl(.03, .02, .13, 10), DARK, x, .065, z);
// 丸いラグ・低い机・マグ・本
H.add(cyl(1.28, 1.3, .018, 56), 0xe7dcc4, -.85, .009, 6.0); H.add(new THREE.TorusGeometry(1.12, .03, 6, 60), 0xb7774a, -.85, .012, 6.0, { rx: Math.PI / 2, s: [1, 1, .3] }); H.add(new THREE.TorusGeometry(.72, .02, 6, 50), 0x6f8f9b, -.85, .015, 6.0, { rx: Math.PI / 2, s: [1, 1, .3] });
H.add(rb(.62, .05, 1.15, .02), WOOD, -.95, .38, 6.0); for (const x of [-1.2, -.7]) for (const z of [5.5, 6.5]) H.add(cyl(.024, .018, .36, 10), DARK, x, .18, z); H.add(cyl(.042, .036, .095, 20), 0xf7f7f4, -.86, .452, 5.72); H.add(new THREE.TorusGeometry(.028, .007, 6, 14), 0xf7f7f4, -.812, .452, 5.72); H.add(rb(.17, .025, .24, .008), 0xc9574a, -1.02, .418, 6.12, { ry: .3 }); H.add(rb(.16, .02, .22, .008), 0x3d6f8e, -1.01, .44, 6.13, { ry: -.1 }); H.add(cyl(.11, .08, .03, 24), 0xeef0ee, -.86, .42, 6.36); for (let i = 0; i < 4; i++) H.add(cyl(.03, .03, .014, 14), 0xc98f4e, -.88 + (i % 2) * .05, .442, 6.34 + (i >> 1) * .05);
// 食卓といす（開始の場所のとなり）
H.add(rb(1.0, .045, 1.5, .02), WOOD, -1.55, .72, 8.75); for (const x of [-1.98, -1.12]) for (const z of [8.1, 9.4]) H.add(rb(.06, .7, .06, .012), DARK, x, .35, z); for (const [x, z, r] of [[-.86, 8.45, -1.57], [-.86, 9.15, -1.57], [-1.55, 7.75, 0]]) { const c = Math.cos(r), s = Math.sin(r), q = (a, b, d) => [x + a * c + d * s, b, z - a * s + d * c]; H.add(rb(.4, .04, .4, .015), 0xd0a878, ...q(0, .43, 0), { ry: r }); H.add(rb(.4, .42, .03, .012), 0xc29766, ...q(0, .68, -.19), { ry: r }); for (const a of [-.17, .17]) for (const d of [-.17, .17]) H.add(cyl(.016, .013, .42, 8), DARK, ...q(a, .21, d)); } H.add(cyl(.12, .07, .07, 26), 0xffffff, -1.5, .78, 8.6); for (let i = 0; i < 5; i++) H.add(sph(.036, 12), [0xd83a2c, 0xe8a02c, 0x8bb63c][i % 3], -1.5 + Math.cos(i * 1.26) * .055, .815 + (i === 4 ? .035 : 0), 8.6 + Math.sin(i * 1.26) * .055);
// テレビ台とテレビ・本だな・観葉植物・ゆか置きの明かり・時計・絵
H.add(rb(.36, .42, 1.7, .02), 0xc9a274, 2.98, .23, 6.6); for (const z of [6.15, 7.05]) H.add(box(.01, .3, .8), 0xb58c5e, 2.795, .23, z); H.add(rb(.05, .72, 1.25, .015), 0x15181c, 2.98, .85, 6.6); H.add(rb(.2, .02, .4, .008), 0x222, 2.98, .455, 6.6);
H.add(rb(.32, 1.75, 1.1, .015), 0xcaa777, -3.0, .88, 9.2); for (let r = 0; r < 4; r++) for (let i = 0; i < 9; i++) { const h = .2 + rnd() * .1; H.add(box(.2, h, .07 + rnd() * .03), [0xb74a3d, 0x3d6f8e, 0xe0b04a, 0x5f8d5a, 0xece4d2, 0x7a5a8c][Math.floor(rnd() * 6)], -2.85, .14 + r * .41 + h / 2, 8.76 + i * .108); } for (let r = 0; r < 4; r++) H.add(box(.02, .03, 1.02), 0xe2c497, -2.835, .13 + r * .41, 9.2);
H.add(cyl(.17, .13, .3, 22), 0xe8e2d6, -2.7, .15, 3.05); H.add(cyl(.02, .025, .5, 8), 0x7a5a3c, -2.7, .5, 3.05); for (let i = 0; i < 16; i++) { const a = i * 2.4, r = .16 + (i % 4) * .05; H.add(sph(.14, 10), i % 2 ? 0x4f8a4a : 0x68a457, -2.7 + Math.cos(a) * r, .72 + i * .035, 3.05 + Math.sin(a) * r, { rz: Math.cos(a) * -.9, rx: Math.sin(a) * .9, s: [.5, 1.15, .13] }); }
H.add(cyl(.15, .16, .03, 24), DARK, -2.75, .015, 7.75); H.add(cyl(.012, .012, 1.45, 8), DARK, -2.75, .74, 7.75);
const clockG = new THREE.Group(); clockG.position.set(-.35, 1.86, 2.53); scene.add(clockG); { const a = mk(clockG, cyl(.17, .17, .03, 40), 0x6a4a30); a.rotation.x = Math.PI / 2; const b = mk(clockG, cyl(.15, .15, .036, 40), 0xfdfaf2); b.rotation.x = Math.PI / 2; for (let i = 0; i < 12; i++) { const q = i * Math.PI / 6, z = mk(clockG, box(.008, i % 3 ? .018 : .03, .004), 0x3a2c20, Math.sin(q) * .127, Math.cos(q) * .127, .02); z.rotation.z = -q; } } const hand = (l, w) => { const q = new THREE.Group(); q.position.z = .024; clockG.add(q); mk(q, box(w, l, .004), 0x2a2018, 0, l / 2 - .01, 0); return q; }, hH = hand(.08, .013), hM = hand(.12, .009);
for (const [x, y, w, h, c] of [[-1.5, 1.62, .5, .36, 0x7fb0c4], [-2.1, 1.55, .3, .4, 0xe2b45a]]) { H.add(rb(w + .05, h + .05, .02, .008), 0x6a4a30, x, y, 2.515); H.add(box(w, h, .012), c, x, y, 2.53); H.add(sph(.06, 14), 0xfff1c0, x + .08, y + .06, 2.538, { s: [1, 1, .1] }); H.add(sph(.2, 16), 0x5f8d5a, x - .05, y - h * .42, 2.538, { s: [w * 1.6, .45, .04] }); }
// 犬のベッド・うつわ・おもちゃ
const BED = [2.3, 8.3]; H.add(new THREE.TorusGeometry(.36, .1, 12, 36), 0xb98d62, BED[0], .1, BED[1], { rx: Math.PI / 2 }); H.add(cyl(.36, .36, .07, 34), 0xf3e8d6, BED[0], .05, BED[1]); H.add(rb(.3, .035, .26, .012), 0x86a7bd, BED[0] + .05, .1, BED[1] - .05, { ry: .4 });
const BOWL = [2.62, 5.15]; H.add(cyl(.11, .135, .06, 28), 0x3f7fb5, BOWL[0], .03, BOWL[1] + .38); H.add(cyl(.095, .095, .005, 24), 0xa9d3ea, BOWL[0], .058, BOWL[1] + .38); H.add(rb(.5, .008, .85, .003), 0xd7dfe0, BOWL[0], .004, BOWL[1] + .18);
const bowl = new THREE.Group(); scene.add(bowl); bowl.position.set(BOWL[0], 0, BOWL[1]); mk(bowl, cyl(.115, .14, .065, 30), 0xd6452f, 0, .033, 0); { const b = new Batch(); for (let i = 0; i < 46; i++) { const a = i * 2.4, r = Math.sqrt(i / 46) * .088; b.add(sph(.014, 7), i % 3 ? 0x9a6236 : 0xb67c46, Math.cos(a) * r, .066 + (1 - r / .09) * .022, Math.sin(a) * r, { s: [1, .7, 1] }); } b.mesh(MAT, bowl); }
for (const z of [5.0, 5.12]) H.add(sph(.028, 10), 0xf4efe2, 1.75, .028, z); H.add(cyl(.014, .014, .13, 10), 0x3f8fd8, 1.75, .028, 5.06, { rx: Math.PI / 2 });
// 玄関：タイル・くつ・くつ箱・かさ立て・マット
{ const c = document.createElement('canvas'); c.width = c.height = 256; const g = c.getContext('2d'); g.fillStyle = '#a7a196'; g.fillRect(0, 0, 256, 256); for (let i = 0; i < 4; i++) for (let j = 0; j < 4; j++) { g.fillStyle = `hsl(36,8%,${60 + rnd() * 9}%)`; g.fillRect(i * 64 + 2, j * 64 + 2, 60, 60); } const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(3, 1.8); t.anisotropy = 8; plane(6.4, 1.32, new THREE.MeshStandardMaterial({ map: t, roughness: .6 }), 0, .002, 3.14); }
H.add(box(6.4, .05, .06), DARK, 0, .02, 3.8); H.add(rb(.34, .95, 1.1, .02), 0xd8b98c, 3.0, .48, 3.2); H.add(cyl(.09, .09, .4, 16), 0x4a5a63, 2.55, .2, 2.66); for (const [i, c] of [[0, 0x3f7fb5], [1, 0xd6452f]]) H.add(cyl(.028, .012, .72, 10), c, 2.52 + i * .06, .46, 2.65, { rz: .08 - i * .16 });
const shoe = (x, z, c, r) => { for (const d of [-.06, .06]) { const a = x + d * Math.cos(r), b = z - d * Math.sin(r); H.add(sph(.05, 14), c, a, .042, b, { ry: r, s: [.8, .72, 1.55] }); H.add(sph(.042, 12), c, a - Math.sin(r) * -.04, .066, b - Math.cos(r) * -.04, { ry: r, s: [.9, .8, .9] }); H.add(rb(.082, .018, .25, .008), 0xf4f1ea, a, .01, b, { ry: r }); } }; const SHOE = [2.45, 3.25]; shoe(SHOE[0], SHOE[1], 0x3c4a78, .12); shoe(2.12, 3.42, 0xc9574a, -.25);
const inner = H.mesh(); { const m = WB.mesh(texMat({ amp: .05, scale: 40, rough: .95 })); m.receiveShadow = true; }
const shade = new THREE.Mesh(new THREE.CylinderGeometry(.13, .22, .28, 28, 1, true), new THREE.MeshStandardMaterial({ color: 0xffe9c2, emissive: 0xffc877, emissiveIntensity: .5, side: THREE.DoubleSide })); shade.position.set(-2.75, 1.55, 7.75); scene.add(shade);
{ const l = mk(scene, cyl(.3, .27, .08, 36), new THREE.MeshStandardMaterial({ color: 0xffffff, emissive: 0xfff1d6, emissiveIntensity: 1.1 }), -.2, 2.42, 6.6); l.castShadow = false; }
const tv = new THREE.Mesh(new THREE.PlaneGeometry(1.17, .65), new THREE.MeshBasicMaterial({ color: 0x1d2a33 })); tv.position.set(2.952, .85, 6.6); tv.rotation.y = -Math.PI / 2; scene.add(tv);
const door = new THREE.Group(); door.position.set(1.06, 0, 2.44); scene.add(door); { const b = new Batch(); b.add(rb(1.08, 2.06, .05, .01), 0x7a4f2f, .5, 1.035, 0); for (const y of [.55, 1.45]) b.add(rb(.62, .7, .058, .02), 0x8b5d39, .49, y, 0); b.add(cyl(.012, .012, .3, 10), 0xd9c48a, .87, 1.02, .05); b.add(cyl(.012, .012, .3, 10), 0xd9c48a, .87, 1.02, -.05); b.mesh(MAT, door); }
{ // 家の外がわ
  const b = new Batch(); b.add(box(6.8, 2.75, .1), 0xe9dfcd, 0, -5, 0); b.add(box(4.2, 2.6, .05), 0xe6d9c2, -1.1, 1.3, 2.35); b.add(box(1.2, 2.6, .05), 0xe6d9c2, 2.68, 1.3, 2.35); b.add(box(1.02, .5, .05), 0xe6d9c2, 1.57, 2.35, 2.35); b.add(box(1.7, .07, .8), 0x5b6770, 1.57, 2.28, 2.0); b.add(box(7.4, .12, 8.6), 0x586069, 0, 2.66, 6.2); const s = new THREE.Shape([new THREE.Vector2(-4, 0), new THREE.Vector2(4, 0), new THREE.Vector2(0, 1.9)]), r = new THREE.ExtrudeGeometry(s, { depth: 8.4, bevelEnabled: false }); b.add(r, 0x8d4f3f, 0, 2.7, 2.0); b.add(box(1.5, .9, .06), 0x9cc6dc, -1.4, 1.45, 2.32); for (const x of [-2.18, -1.4, -.62]) b.add(box(.06, 1.0, .08), 0xffffff, x, 1.45, 2.31); b.add(box(1.6, .1, 1.0), 0xb9b2a4, 1.57, .02, 1.9); b.mesh(MAT);
}

// ================= 外：庭・道・公園 =================
const canvasTex = (w, f, rx, ry) => { const c = document.createElement('canvas'); c.width = c.height = w; f(c.getContext('2d'), w); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(rx, ry); t.anisotropy = 8; return t; };
const grassT = (rx, ry) => canvasTex(512, (g, w) => { g.fillStyle = '#5c8a3a'; g.fillRect(0, 0, w, w); for (let i = 0; i < 9000; i++) { g.strokeStyle = `hsla(${84 + rnd() * 20},${38 + rnd() * 18}%,${27 + rnd() * 20}%,.55)`; g.lineWidth = 1.2; const x = rnd() * w, y = rnd() * w; g.beginPath(); g.moveTo(x, y); g.lineTo(x + rnd() * 6 - 3, y - 4 - rnd() * 8); g.stroke(); } }, rx, ry);
const gritT = (base, rx, ry) => canvasTex(256, (g, w) => { g.fillStyle = base; g.fillRect(0, 0, w, w); for (let i = 0; i < 4200; i++) { g.fillStyle = rnd() > .5 ? 'rgba(255,255,255,.09)' : 'rgba(0,0,0,.1)'; g.fillRect(rnd() * w, rnd() * w, 1.6, 1.6); } }, rx, ry);
plane(90, 120, new THREE.MeshStandardMaterial({ map: grassT(46, 62), roughness: .95 }), 0, -.02, -30); plane(1.5, 4.9, new THREE.MeshStandardMaterial({ map: gritT('#b8ab97', 2, 6), roughness: .9 }), 1.55, .0, -.35); plane(90, 1.6, new THREE.MeshStandardMaterial({ map: gritT('#b7b3aa', 60, 1.2), roughness: .9 }), 0, .0, -2.4); plane(90, 4, new THREE.MeshStandardMaterial({ map: gritT('#5d6166', 60, 3), roughness: .92 }), 0, -.005, -5.2); plane(90, 1.0, new THREE.MeshStandardMaterial({ map: gritT('#b7b3aa', 60, .8), roughness: .9 }), 0, .0, -7.7);
const O = new Batch(), G2 = new Batch(); for (let i = 0; i < 6; i++) O.add(box(.42, .008, 3.6), 0xf0f0ec, -.45 + i * .78, .001, -5.2); for (const z of [-3.2, -7.18]) O.add(box(90, .1, .14), 0xc9c5bb, 0, .02, z); for (let i = 0; i < 9; i++) if (i < 3 || i > 5) O.add(box(1.8, .008, .1), 0xe9e6da, -16 + i * 4.2, .001, -5.2);
for (let i = 0; i < 7; i++) O.add(rb(.62, .03, .46, .02), i % 2 ? 0xa49a88 : 0xb3a996, 1.55 + (i % 2 ? .12 : -.1), .01, 1.0 - i * .52, { ry: rnd() * .3 });
// 公園の砂の道
{ const s = new THREE.Shape(), c = [[.2, 8.1], [-.1, 11], [-.6, 14], [-.5, 17], [.6, 20], [2.2, 23], [4.5, 26], [7.6, 29.4], [12, 33], [18, 37]], L = [], R = []; c.forEach(([x, z]) => { L.push([x + 1.6, z]); R.push([x + 2.9 + Math.max(0, z - 23) * .06, z]); }); const pts = [...L, ...R.reverse()]; const sl = new THREE.SplineCurve(L.map(p => new THREE.Vector2(...p))).getPoints(44), sr = new THREE.SplineCurve(R.map(p => new THREE.Vector2(...p))).getPoints(44); [...sl, ...sr].forEach((p, i) => i ? s.lineTo(p.x, p.y) : s.moveTo(p.x, p.y)); const m = new THREE.Mesh(new THREE.ShapeGeometry(s), new THREE.MeshStandardMaterial({ map: gritT('#cdb88f', .6, .6), roughness: .95, side: THREE.DoubleSide })); m.rotation.x = -Math.PI / 2; m.position.y = .004; m.receiveShadow = true; scene.add(m); }
// 電柱・街灯・公園の門と柵
const POLE = [-1.45, -2.75]; O.add(cyl(.13, .17, 7.5, 18), 0x9b9a94, POLE[0], 3.75, POLE[1]); O.add(box(1.5, .09, .09), 0x7f8386, POLE[0], 6.7, POLE[1]); O.add(rb(.3, .62, .06, .02), 0xe8c23c, POLE[0], 1.5, POLE[1] + .16);
O.add(cyl(.05, .07, 3.4, 14), 0x3e4a50, 3.1, 1.7, -14.5); O.add(cyl(.17, .1, .3, 20), 0xfff2cf, 3.1, 3.5, -14.5); O.add(cyl(.02, .2, .1, 20), 0x3e4a50, 3.1, 3.7, -14.5);
for (const x of [-1.35, 2.15]) { O.add(rb(.32, 1.15, .32, .04), 0x8d6d57, x, .57, -8.35); O.add(rb(.4, .08, .4, .03), 0xcfc4b0, x, 1.18, -8.35); } for (let i = 0; i < 22; i++) for (const s of [-1, 1]) { const x = s < 0 ? -1.9 - i * .42 : 2.7 + i * .42; O.add(cyl(.02, .02, .72, 8), 0x4f7d5e, x, .36, -8.35); } for (const y of [.25, .68]) for (const x of [-6.2, 7.0]) O.add(box(9.1, .04, .03), 0x4f7d5e, x, y, -8.35);
// すべり台・ベンチ・花だん・水飲み場
O.add(rb(.9, .06, .9, .02), 0xe0a23c, -6.2, 1.5, -18); for (const x of [-6.6, -5.8]) for (const z of [-18.4, -17.6]) O.add(cyl(.035, .035, 2.2, 10), 0xd6452f, x, 1.1, z); O.add(rb(.7, .05, 2.7, .02), 0x3f8fd8, -6.2, .8, -16.5, { rx: .58 }); for (const x of [-6.57, -5.83]) O.add(rb(.05, .2, 2.7, .02), 0xd6452f, x, .87, -16.5, { rx: .58 }); for (let i = 0; i < 5; i++) O.add(cyl(.02, .02, .8, 8), 0xf2f2f2, -6.2, .25 + i * .28, -18.45, { rz: Math.PI / 2 });
const BENCH = [3.95, -20.4]; for (let i = 0; i < 4; i++) O.add(rb(1.6, .035, .1, .012), 0xa06c3e, BENCH[0], .42, BENCH[1] - .2 + i * .12, {}); for (let i = 0; i < 3; i++) O.add(rb(1.6, .09, .03, .012), 0xa06c3e, BENCH[0], .56 + i * .12, BENCH[1] - .27 - i * .025); for (const x of [-.65, .65]) O.add(rb(.05, .42, .42, .02), 0x3e4a50, BENCH[0] + x, .21, BENCH[1]);
O.add(cyl(.14, .17, .75, 20), 0xb9b4a8, -3.4, .38, -11.2); O.add(cyl(.24, .16, .1, 24), 0xcfcabd, -3.4, .8, -11.2); O.add(cyl(.19, .19, .01, 24), 0x8cc3de, -3.4, .852, -11.2);
for (let i = 0; i < 26; i++) { const a = i / 26 * Math.PI * 2; O.add(rb(.24, .16, .14, .04), i % 2 ? 0x9b9184 : 0xaca294, -3.3 + Math.cos(a) * 1.35, .06, -14.6 + Math.sin(a) * .8, { ry: -a + 1.57 }); } O.add(cyl(1.3, 1.3, .08, 40), 0x6b4a33, -3.3, .03, -14.6, { s: [1, 1, .6] });
// 近所の家・遠くの町・庭のへい
const hs = (x, z, w, h, d, c, r, ry = 0) => { G2.add(box(w, h, d), c, x, h / 2, z, { ry }); const s = new THREE.Shape([new THREE.Vector2(-w * .58, 0), new THREE.Vector2(w * .58, 0), new THREE.Vector2(0, w * .3)]), e = new THREE.ExtrudeGeometry(s, { depth: d * 1.12, bevelEnabled: false }); e.translate(0, 0, -d * .56); G2.add(e, r, x, h, z, { ry }); const c0 = Math.cos(ry), s0 = Math.sin(ry); for (const q of [-.26, .26]) for (const y of h > 4 ? [1.4, 3.9] : [1.4]) for (const f of [-1, 1]) G2.add(box(w * .24, 1.0, .06), 0x8fbad0, x + q * w * c0 + f * (d / 2 + .02) * s0, y, z - q * w * s0 + f * (d / 2 + .02) * c0, { ry }); };
hs(-12.5, 1.5, 7, 5, 7, 0xdcd5c8, 0x5c6b78); hs(11, 5, 7.4, 5.2, 7, 0xd8c6ae, 0x7c5444); hs(-19, 3, 7, 5, 7, 0xe5dccd, 0x4f6a5c); hs(20, 4, 7, 5, 7, 0xc9d2d4, 0x6b5a4e); hs(-24, -14, 6, 5, 8, 0xe2d2bd, 0x7c5444, 1.57); hs(25, -22, 6, 5, 8, 0xd9dcd6, 0x5c6b78, 1.57); for (let i = 0; i < 13; i++) { const h = 6 + rnd() * 13; G2.add(box(6 + rnd() * 4, h, 6), [0xb9c4ca, 0xc8c2b6, 0xaab7bf][i % 3], -54 + i * 9 + rnd() * 3, h / 2, -70 - rnd() * 14); }
O.mesh(); G2.mesh(MAT);
// 木（葉のかたまり）
const blob = (r, d, c0, c1) => { const g = new THREE.IcosahedronGeometry(r, d), p = g.attributes.position, a = V3(), C = [], x = new THREE.Color(), A = new THREE.Color(c0), B = new THREE.Color(c1), f = (x, y, z) => Math.sin(x * 7 + y * 3) * .5 + Math.sin(y * 9 - z * 6) * .35 + Math.sin(z * 11 + x * 5) * .3; for (let i = 0; i < p.count; i++) { a.fromBufferAttribute(p, i); const q = 1 + f(a.x / r * .8, a.y / r * .8, a.z / r * .8) * .13; p.setXYZ(i, a.x * q, a.y * q, a.z * q); const l = a.length(), f2 = (q - 1) * 1.6; g.attributes.normal.setXYZ(i, a.x / l + Math.sin(a.y / r * 9) * f2, a.y / l + .15, a.z / l + Math.cos(a.x / r * 9) * f2); x.copy(A).lerp(B, clamp(a.y / r * .5 + .5)); C.push(x.r, x.g, x.b); } g.setAttribute('color', new THREE.Float32BufferAttribute(C, 3)); return g; };
const treeOf = d => { const b = new Batch(); b.add(cyl(.09, .17, 1.9, 12), 0x7a5a3e, 0, .95, 0); for (const [x, z, r] of [[.35, .1, .5], [-.35, -.12, .45], [.05, -.4, .3]]) b.add(cyl(.035, .07, .9, 8), 0x7a5a3e, x * .6, 1.85, z * .6, { rz: -x * 1.4, rx: z * 1.4 }); for (const [x, y, z, r] of [[0, 2.7, 0, .95], [.75, 2.3, .15, .62], [-.72, 2.35, -.1, .66], [.1, 2.25, .72, .58], [-.1, 2.3, -.75, .6], [.25, 3.3, -.1, .58]]) b.add(blob(r, d, 0x35602c, 0x7fae4c), 0, x, y, z, { ry: x * 9 }); return b.geo(); }, treeG = treeOf(2);
const inst = (geo, mat, list) => { const m = new THREE.InstancedMesh(geo, mat, list.length), q = new THREE.Object3D(); list.forEach((o, i) => { q.position.set(o[0], o[1], o[2]); q.rotation.set(0, o[4] ?? rnd() * 6.28, 0); const s = o[3] ?? 1; Array.isArray(s) ? q.scale.set(...s) : q.scale.setScalar(s); q.updateMatrix(); m.setMatrixAt(i, q.matrix); if (o[5]) m.setColorAt(i, new THREE.Color(o[5])); }); m.castShadow = m.receiveShadow = true; m.computeBoundingSphere(); scene.add(m); return m; };
const TREE = [2.45, -18.2], TREES = inst(treeG, LEAF, [[TREE[0] + 3.2, 0, TREE[1] - .2, 1.35], [-4.7, 0, -21.5, 1.5], [-8.2, 0, -13, 1.25], [7.6, 0, -12.5, 1.3], [-1.6, 0, -26.5, 1.6], [8.6, 0, -25, 1.45], [-10.5, 0, -24, 1.6], [-6.2, 0, .4, 1.0]]); TREES.castShadow = true; inst(treeOf(1), LEAF, [[-14, 0, -28, 1.7], [13.5, 0, -31, 1.8], [2.5, 0, -35, 1.9], [-6.5, 0, -36, 1.7], [15, 0, -17, 1.4]]).castShadow = false;
const FAR = [], YARD = [];
// 生け垣
{ const g = blob(.42, 1, 0x2f5a2a, 0x6b9c45), L = []; for (let i = 0; i < 14; i++) for (const x of [-.35, 3.5]) L.push([x + rnd() * .12, .32 + rnd() * .06, 1.9 - i * .28, [.85, 1.0 + rnd() * .15, .8]]); const Q = L.slice(0, 26); for (let i = 0; i < 9; i++) Q.push([-6.4 - rnd() * .3, .35, 2.6 + i * .8, [1.1, 1.3 + rnd() * .3, 1.1]]); inst(g, LEAF, Q); }
// 草むら（犬の目の高さだと、草が高く見える）
{ const g = new THREE.BufferGeometry(), P = [], C = [], N = [], a = new THREE.Color(0x3f6b28), b = new THREE.Color(0x9cc75a); for (let i = 0; i < 6; i++) { const r = i * 1.05, x = Math.cos(r) * .018, z = Math.sin(r) * .018, w = .0055, h = .055 + (i % 3) * .018, bx = Math.cos(r) * .03, bz = Math.sin(r) * .03, c = Math.cos(r + 1.57) * w, s = Math.sin(r + 1.57) * w; P.push(x - c, 0, z - s, x + c, 0, z + s, x + bx, h, z + bz); for (const q of [a, a, b]) C.push(q.r, q.g, q.b); for (let k = 0; k < 3; k++) N.push(bx * 4, 1, bz * 4); } g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(N, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(C, 3));
  const L = [], L2 = []; const onP = (x, z) => { const u = clamp((-z - 8) / 18), c = [.2, -.1, -.6, -.5, .6, 2.2, 4.5], i = Math.min(5, Math.floor(u * 6)), m = lerp(c[i], c[i + 1], u * 6 - i) + 2.25; return Math.abs(x - m) < .72; }; let n = 0; while (L.length < (narrow ? 1900 : 2600) && n++ < 20000) { const q = Math.pow(rnd(), 1.5), x = -.4 + (rnd() - .5) * lerp(4.5, 14, q), z = -9 - rnd() * 14; if (!onP(x, z)) L.push([x, -.012, z, .75 + rnd() * .75]); } for (let i = 0; i < 460; i++) { const s = rnd() > .5; L2.push([s ? 2.5 + rnd() * .75 : .1 + rnd() * .55, -.012, 1.5 - rnd() * 2.8, .8 + rnd() * .7]); }
  const gm = texMat({ rough: .9, amp: .3, scale: 5, sway: .35, side: THREE.DoubleSide }); for (const q of [L, L2]) { const m = inst(g, gm, q); m.castShadow = false; m.layers.set(1); if (q === L) FAR.push(m); else YARD.push(m); } }
// 花
{ const b = new Batch(); b.add(new THREE.CylinderGeometry(.004, .005, .2, 3, 1, true), 0x4f8a3e, 0, .1, 0); b.add(new THREE.OctahedronGeometry(.015, 0), 0xf0c23c, 0, .205, .0); const g = b.geo(), p = new Batch(); for (let i = 0; i < 5; i++) p.add(new THREE.TetrahedronGeometry(.03, 0), 0xffffff, Math.cos(i * 1.257) * .026, .203, Math.sin(i * 1.257) * .026, { ry: -i * 1.257, s: [1.1, .3, .9] }); const L = [], C = [0xe2453a, 0xf3c53c, 0x5a78d8, 0xf4f4f4, 0xe87fae]; for (let i = 0; i < 110; i++) { const a = rnd() * 6.28, r = Math.sqrt(rnd()) * 1.15; L.push([-3.3 + Math.cos(a) * r, .05, -14.6 + Math.sin(a) * r * .58, .9 + rnd() * .6, 0, C[Math.floor((a / 6.28) * 5)]]); } for (let i = 0; i < 40; i++) L.push([-2.4 + rnd() * 4, -.02, -16.8 - rnd() * 5, .4 + rnd() * .25, 0, C[3 - (i % 2) * 2]]); for (const m of [inst(g, MAT, L.map(o => o.slice(0, 5))), inst(p.geo(), MAT, L)]) { m.castShadow = false; m.layers.set(1); FAR.push(m); } }

// 接地の影（家具の下）
{ const c = document.createElement('canvas'); c.width = c.height = 64; const g = c.getContext('2d'), q = g.createRadialGradient(32, 32, 4, 32, 32, 32); q.addColorStop(0, 'rgba(30,18,8,.55)'); q.addColorStop(1, 'rgba(30,18,8,0)'); g.fillStyle = q; g.fillRect(0, 0, 64, 64); const m = new THREE.MeshBasicMaterial({ map: new THREE.CanvasTexture(c), transparent: true, depthWrite: false }); let k = 0; for (const [x, z, w, d] of [[-2.55, 5.9, 1.7, 2.8], [-.95, 6, 1.0, 1.6], [-1.5, 8.75, 1.9, 2.3], [2.95, 6.6, .9, 2.3], [2.3, 8.3, 1.2, 1.2], [2.62, 5.15, .42, .42], [2.62, 5.53, .42, .42], [-2.7, 3.05, .6, .6], [2.95, 3.2, .8, 1.5], [2.3, 3.32, .8, .5]]) { const p = new THREE.Mesh(new THREE.PlaneGeometry(w, d), m); p.rotation.x = -Math.PI / 2; p.position.set(x, .021 + k++ * .0004, z); scene.add(p); } }
// ボール（くらべる用：赤と青を2組）
const ballM = [0xd6302a, 0x2864dc].map(c => new THREE.MeshStandardMaterial({ color: c, roughness: .55 })), balls = [[-.74, 0], [-.27, 1], [.27, 0], [.74, 1]].map(([x, k], i) => { const b = mk(scene, sph(.13, 22), ballM[k], x - .35, .125, -15.0 + (i % 2) * .1); return b; });

// ================= 登場する人と犬とネコ =================
const owner = person({ h: 1.8, shirt: 0x4b7fae, pants: 0x3e4a5e }); scene.add(owner); { const h = owner.userData.part.head, m = mk(h, new THREE.TorusGeometry(.045, .006, 6, 16, Math.PI), 0xa2513f, 0, -.045, .138); m.rotation.z = Math.PI; m.castShadow = false; }
const me = dog(), pal = dog({ base: 0x8b8178, cream: 0xf5f1ea, collar: 0x7b4fc0 }), kitty = cat(); scene.add(me, pal, kitty); pal.position.set(TREE[0] + .55, 0, -19.4); pal.rotation.y = -.9; pal.scale.setScalar(.92); kitty.position.set(-1.9, 0, -11.3); kitty.rotation.y = 1.0;
const leash = new THREE.Line(new THREE.BufferGeometry().setAttribute('position', new THREE.BufferAttribute(new Float32Array(72), 3)), new THREE.LineBasicMaterial({ color: 0xb03a2e })); leash.frustumCulled = false; scene.add(leash);
// 自分の鼻先（犬の目線のときに下に少し見える）
scene.add(camera); const snout = new THREE.Group(); camera.add(snout); { const g = melt([[0, 0, .1, 0, -.004, -.02, .052, .034], [0, -.012, -.015, 0, -.014, -.035, .036, .03]], { cell: .009, k: .02, col: (x, y) => new THREE.Color(0xa98560).lerp(new THREE.Color(0xeee3d2), sm(.014, .034, Math.abs(x)) * .8) }); const a = mk(snout, g, FUR); a.castShadow = false; const n = mk(snout, sph(.021, 18), new THREE.MeshStandardMaterial({ color: 0x1a1412, roughness: .3 }), 0, .012, -.062); n.scale.set(1.15, .75, .8); n.castShadow = false; snout.position.set(0, -.118, -.215); snout.scale.set(1.05, .8, .9); snout.traverse(o => o.layers.set(1)); camera.layers.enable(1); }
// 音の輪（帰ってきた！）
const rings = Array.from({ length: 5 }, () => { const m = new THREE.Mesh(new THREE.TorusGeometry(1, .012, 8, 48), new THREE.MeshBasicMaterial({ color: 0xffd45a, transparent: true, opacity: 0, depthWrite: false })); m.position.set(1.55, .7, 2.6); scene.add(m); return m; });
// 目の高さの線（はじめの場面）
const eyeLine = (c) => { const m = new THREE.Mesh(box(2.4, .008, .008), new THREE.MeshBasicMaterial({ color: c, transparent: true, opacity: .9 })); scene.add(m); return m; }, eH = eyeLine(0x2f6fd0), eD = eyeLine(0xe2512f);

// ================= 歩く道 =================
const path = new THREE.CatmullRomCurve3([[.75, 8.7], [.45, 7.2], [.6, 5.6], [1.35, 4.3], [1.57, 2.9], [1.55, .8], [1.45, -1.6], [.9, -4.2], [.35, -7.2], [.2, -10], [-.2, -12.6], [-.45, -15.2], [-.1, -17.4], [1.3, -19.2]].map(([x, z]) => V3(x, 0, z)), false, 'centripetal'), LEN = path.getLength(); IM.len = LEN;
const at = u => path.getPointAt(clamp(u)), tan = u => path.getTangentAt(clamp(u)), yawOf = d => Math.atan2(-d.x, -d.z);
const heading = u => { const a = at(u), b = at(Math.min(1, u + 2.6 / LEN)); b.sub(a); if (b.length() < 1.2) b.copy(tan(u)); return yawOf(b); };
const right = y => V3(Math.cos(y), 0, -Math.sin(y)), fwd = y => V3(-Math.sin(y), 0, -Math.cos(y));

// ================= におい =================
const ODOR = { food: 0xff9a2e, owner: 0xff6fa8, dog: 0xa87bff, cat: 0x4fe08a, flower: 0xffe04d };
const od = (() => {
  const A = [], B = [], C = [], c = new THREE.Color(), put = (x, y, z, col, kind, size, str, age, ang) => { c.setHex(col); A.push(x, y, z, rnd()); B.push(c.r, c.g, c.b, kind); C.push(size, str, age, ang ?? rnd()); };
  const cloud = (x, y, z, r, col, n, size, str = 1) => { for (let i = 0; i < n; i++) { const a = rnd() * 6.28, q = Math.sqrt(rnd()) * r; put(x + Math.cos(a) * q, y + rnd() * r * .5, z + Math.sin(a) * q, col, 0, size * (.7 + rnd() * .7), str, 0); } };
  const K = narrow ? .7 : 1, N = n => Math.round(n * K);
  cloud(BOWL[0], .1, BOWL[1], .12, ODOR.food, N(90), .3); cloud(2.3, .06, 3.32, .22, ODOR.owner, N(110), .34); cloud(-2.45, .45, 5.6, .35, ODOR.owner, N(46), .34, .6); cloud(-1.5, .85, 8.6, .12, ODOR.food, N(40), .24, .7);
  cloud(POLE[0], .22, POLE[1] + .12, .2, ODOR.dog, N(110), .34); cloud(-3.3, .2, -14.6, .95, ODOR.flower, N(130), .42, .75); cloud(kitty.position.x, .15, kitty.position.z, .16, ODOR.cat, N(80), .3); cloud(pal.position.x, .3, pal.position.z, .2, ODOR.dog, N(90), .36); cloud(BENCH[0] - .4, .5, BENCH[1], .14, ODOR.food, N(60), .28, .9);
  // 通ったあとの道すじ：点（足あと）ごとに、通った順の時間をもつ
  const trail = (pts, col, step, old, human) => { const cv = new THREE.CatmullRomCurve3(pts.map(p => V3(p[0], 0, p[1]))), L = cv.getLength(), n = Math.floor(L / step), p = V3(), t = V3(); for (let i = 0; i <= n; i++) { const u = i / n; cv.getPointAt(u, p); cv.getTangentAt(u, t); const s = i % 2 ? 1 : -1, x = p.x - t.z * .07 * s, z = p.z + t.x * .07 * s; put(x, .03, z, col, human ? 3 : 2, human ? .27 : .13, 1, (1 - u) * old, Math.atan2(t.z, t.x)); for (let k = 0; k < (narrow ? 3 : 5); k++) put(x + (rnd() - .5) * .16, .05 + rnd() * .12, z + (rnd() - .5) * .16, col, 1, .2 + rnd() * .16, .8, (1 - u) * old); } };
  trail([[-1.6, 5.2], [-.3, 5.0], [.9, 4.4], [1.5, 3.3], [1.55, 1.4], [1.7, -1.2], [2.6, -2.4], [6, -2.5]], ODOR.owner, .42, 8, 1); trail([[-7, -2.3], [-3, -2.35], [-1.6, -2.45], [-.9, -4.2], [-.3, -7.6], [-.9, -10.6], [-1.7, -13], [-.9, -16], [.8, -18.2], [2.6, -19.2]], ODOR.dog, .26, 20); trail([[3.6, -1], [2.4, -3.4], [1.5, -6.6], [.9, -8.8], [-.6, -10], [-1.75, -11.2]], ODOR.cat, .2, 14);
  const q = new THREE.PlaneGeometry(1, 1), g = new THREE.InstancedBufferGeometry(); g.index = q.index; g.setAttribute('position', q.attributes.position); g.setAttribute('iA', new THREE.InstancedBufferAttribute(new Float32Array(A), 4)); g.setAttribute('iB', new THREE.InstancedBufferAttribute(new Float32Array(B), 4)); g.setAttribute('iC', new THREE.InstancedBufferAttribute(new Float32Array(C), 4)); g.instanceCount = A.length / 4;
  const U = { uT: UT, uK: { value: 0 }, uW: { value: 0 }, uAge: { value: 0 }, tD: { value: null }, uRes: { value: new THREE.Vector2() }, uNF: { value: new THREE.Vector2(.04, 420) } };
  const m = new THREE.ShaderMaterial({ transparent: true, depthTest: false, depthWrite: false, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor, uniforms: U, vertexShader: `attribute vec4 iA,iB,iC;uniform float uT,uW,uAge;varying vec2 q;varying vec4 col;varying float vz,sd,kd;
    void main(){float s=iA.w;vec3 o=iA.xyz;float a=0.,z=iC.x;kd=iB.w;sd=s;float ag=iC.z+uAge;
      if(kd<.5){float l=fract(uT*(.10+.05*s)+iC.w);o.y+=l*(.55-.22*abs(uW));o.x+=uW*l*l*2.6+sin(uT*.7+s*40.)*.07*l;o.z+=cos(uT*.6+s*31.)*.09*l;z*=.5+l*1.5;a=sin(3.14159*l)*iC.y*.34*exp(-uAge/90.);}
      else if(kd<1.5){float dr=1.-exp(-ag/10.);float l=fract(uT*.07+iC.w);o.x+=uW*dr*(.35+s*.75)*(.6+.8*l)+sin(uT*.5+s*50.)*.05;o.z+=cos(uT*.4+s*37.)*.05;o.y+=.05*sin(uT*.8+s*20.)+dr*.1*s;z*=1.+1.7*dr;a=iC.y*exp(-ag/45.)*(.24-.07*dr)*(.55+.45*sin(6.283*l));}
      else{a=iC.y*exp(-ag/90.)*.95*(.75+.25*sin(uT*2.-o.z*3.));}
      if(kd>1.5){vec2 f=vec2(cos(iC.w),sin(iC.w));vec2 g=vec2(-f.y,f.x)*position.x*z+f*position.y*z*1.15;vec4 w=vec4(o.x+g.x,o.y,o.z+g.y,1.);vec4 mv=viewMatrix*w;vz=-mv.z;gl_Position=projectionMatrix*mv;}
      else{vec4 mv=viewMatrix*vec4(o,1.);float r=s*6.28+uT*.12*(s-.5);mat2 R=mat2(cos(r),-sin(r),sin(r),cos(r));mv.xy+=R*position.xy*z;vz=-mv.z;gl_Position=projectionMatrix*mv;}
      a*=smoothstep(.15,.75,vz)*smoothstep(34.,14.,vz);q=position.xy*2.;col=vec4(iB.rgb,a);}`,
    fragmentShader: `uniform float uK;uniform sampler2D tD;uniform vec2 uRes,uNF;varying vec2 q;varying vec4 col;varying float vz,sd,kd;${NOISE}
    void main(){float r=length(q),a;if(kd>2.5){a=max(smoothstep(1.,.86,length((q-vec2(0.,.28))/vec2(.34,.6))),smoothstep(1.,.84,length((q-vec2(0.,-.62))/vec2(.26,.3))));}else if(kd>1.5){float p=smoothstep(.42,.3,length((q-vec2(0.,-.28))*vec2(1.,1.25)));for(int i=0;i<4;i++){float t=(float(i)-1.5)*.42;p=max(p,smoothstep(.19,.1,length(q-vec2(sin(t)*.72,cos(t)*.62-.05))));}a=p;}else{if(r>1.)discard;float n=nn(vec3(q*1.6+sd*20.,sd*9.));a=pow(1.-r,1.35)*smoothstep(.18,.75,n+.22);}
      float z=texture2D(tD,gl_FragCoord.xy/uRes).x*2.-1.,d=2.*uNF.x*uNF.y/(uNF.y+uNF.x-z*(uNF.y-uNF.x));float s=kd>1.5?smoothstep(-.12,-.02,d-vz):smoothstep(0.,.16,d-vz);
      a*=col.a*s*uK;if(a<.003)discard;vec3 c=pow(col.rgb,vec3(.4545));gl_FragColor=vec4(c*a*1.15,a*.62);}` });
  const mesh = new THREE.Mesh(g, m); mesh.frustumCulled = false; const s = new THREE.Scene(); s.add(mesh); return { scene: s, U, n: A.length / 4 };
})();

// ================= 目の計算（色・ぼかし・明るさ）と、見える広さの帯 =================
const HF = THREE.HalfFloatType, rt = new THREE.WebGLRenderTarget(4, 4, { type: HF, samples: 4 }); rt.depthTexture = new THREE.DepthTexture(4, 4, THREE.UnsignedIntType);
const FW = narrow ? 150 : 210, atlas = new THREE.WebGLRenderTarget(FW * 4, FW, { type: HF }); atlas.scissorTest = true;
const SPLITCAM = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1), quad = new THREE.PlaneGeometry(2, 2), full = m => { const s = new THREE.Scene(), q = new THREE.Mesh(quad, m); q.frustumCulled = false; s.add(q); return s; };
const EYE = `uniform float uCol,uNight,uSmell,uExp;const mat3 DG=mat3(.29031,.29031,-.02197,.70969,.70969,.02197,0.,0.,1.);
vec3 aces(vec3 x){return clamp((x*(2.51*x+.03))/(x*(2.43*x+.59)+.14),0.,1.);}
vec3 enc(vec3 c){return mix(c*12.92,1.055*pow(max(c,vec3(0.)),vec3(1./2.4))-.055,step(vec3(.0031308),c));}
vec3 eye(vec3 c,float d){c*=uExp*mix(1.,mix(1.,2.,d),uNight);c=aces(c);float y=dot(c,vec3(.2126,.7152,.0722));c=mix(c,vec3(y)*vec3(.86,.97,1.16),uNight*.6);c=mix(c,clamp(DG*c,0.,1.),d*uCol);y=dot(c,vec3(.2126,.7152,.0722));c=mix(c,vec3(.016,.024,.05)+vec3(y)*vec3(.34,.42,.62),uSmell);return enc(c);}`;
const E = { uCol: { value: 1 }, uNight: { value: 0 }, uSmell: { value: 0 }, uExp: { value: 1 } };
const PU = { ...E, tC: { value: rt.texture }, uPx: { value: new THREE.Vector2() }, uR: { value: 0 }, uDog: { value: 0 }, uSplit: { value: -1 }, uLid: { value: 0 }, uAsp: { value: 1 } };
const post = full(new THREE.ShaderMaterial({ depthTest: false, depthWrite: false, uniforms: PU, vertexShader: 'varying vec2 u;void main(){u=uv;gl_Position=vec4(position.xy,0.,1.);}', fragmentShader: `varying vec2 u;uniform sampler2D tC;uniform vec2 uPx;uniform float uR,uDog,uSplit,uLid,uAsp;${EYE}
  void main(){float d=uSplit<0.?uDog:step(uSplit,u.x);vec3 c=min(texture2D(tC,u).rgb,vec3(6.));float r=uR*d;if(r>.2){float w=1.;for(int i=1;i<26;i++){float f=float(i),q=sqrt(f/25.),a=f*2.39996;c+=min(texture2D(tC,u+vec2(cos(a),sin(a))*q*r*uPx).rgb,vec3(6.));w+=1.;}c/=w;}
  c=eye(c,d);vec2 p=(u-.5)*vec2(min(uAsp,1.3),1.);c*=1.-.22*smoothstep(.35,.85,length(p));float l=abs(u.y-.5)*2.+.12*(u.x-.5)*(u.x-.5)*4.,o=1.3*(1.-uLid);c*=1.-smoothstep(o-.12,o,l)*step(.002,uLid);gl_FragColor=vec4(c,1.);}` }));
const SU = { ...E, tA: { value: atlas.texture }, uDog: PU.uDog, uEl: { value: .4 }, uOn: { value: 1 } };
const strip = full(new THREE.ShaderMaterial({ depthTest: false, depthWrite: false, transparent: true, uniforms: SU, vertexShader: 'varying vec2 u;void main(){u=uv;gl_Position=vec4(position.xy,0.,1.);}', fragmentShader: `varying vec2 u;uniform sampler2D tA;uniform float uDog,uEl,uOn;${EYE}
  void main(){float az=(u.x-.5)*6.2831853,el=(u.y-.5)*2.*uEl,k=floor((az+.7853982)/1.5707963),a=az-k*1.5707963;k=mod(k+4.,4.);vec2 q=vec2(tan(a),tan(el)/cos(a))*.5+.5;q.x=clamp(q.x,.004,.996);
  vec3 c=eye(min(texture2D(tA,vec2((q.x+k)/4.,q.y)).rgb,vec3(6.)),uDog);float d=abs(az)*57.29578,lim=mix(90.,120.,uDog),out_=smoothstep(lim-.6,lim+.6,d);c=mix(c,vec3(dot(c,vec3(.333)))*.13,out_);float gain=smoothstep(89.5,90.5,d)*(1.-out_)*uDog;c=mix(c,c*vec3(1.15,.95,.62)+vec3(.13,.07,0.),gain);
  c=mix(c,vec3(.45,.68,1.),1.-smoothstep(.5,1.3,abs(d-90.)));c=mix(c,vec3(1.,.55,.36),(1.-smoothstep(.5,1.3,abs(d-120.)))*max(uDog,.35));gl_FragColor=vec4(c,uOn);}` }));
const faceCam = new THREE.PerspectiveCamera(90, 1, .04, 420); let face = 0, stripOn = 0, tris = 0, fr = 0;
const raw = renderer.render.bind(renderer); renderer.info.autoReset = false; renderer.shadowMap.autoUpdate = false; const SZ = new THREE.Vector2();
renderer.render = () => {
  renderer.getDrawingBufferSize(SZ); if (rt.width !== SZ.x || rt.height !== SZ.y) { rt.setSize(SZ.x, SZ.y); PU.uPx.value.set(1 / SZ.x, 1 / SZ.y); }
  renderer.info.reset(); const shF = fr++ % 3 === 0 || fr < 4; renderer.shadowMap.needsUpdate = shF;
  renderer.setRenderTarget(rt); renderer.autoClear = true; raw(scene, camera);
  if (stripOn > .01 && (!shF || fr < 6)) for (let n = 0; n < (fr < 6 ? 4 : 1); n++) { face = (face + 1) % 4; faceCam.position.copy(camera.position); faceCam.rotation.set(0, cur.yaw - face * Math.PI / 2, 0, 'YXZ'); atlas.viewport.set(face * FW, 0, FW, FW); atlas.scissor.set(face * FW, 0, FW, FW); renderer.setRenderTarget(atlas); raw(scene, faceCam); }
  renderer.setRenderTarget(null); PU.uAsp.value = SZ.x / SZ.y; raw(post, SPLITCAM); renderer.autoClear = false;
  if (od.U.uK.value > .01) { od.U.tD.value = rt.depthTexture; od.U.uRes.value.copy(SZ); raw(od.scene, camera); }
  if (stripOn > .01) { const w = el.clientWidth, h = el.clientHeight, sh = Math.round(w / 6.283 * SU.uEl.value * 2 * 1.12), y = 0; SU.uOn.value = 1; renderer.setViewport(0, y - sh * (1 - stripOn), w, sh); raw(strip, SPLITCAM); renderer.setViewport(0, 0, w, h); el.style.setProperty('--sh', Math.round(sh * stripOn) + 'px'); } else el.style.setProperty('--sh', '0px');
  renderer.autoClear = true; tris = renderer.info.render.triangles;
};

// ================= カメラの場所 =================
const HU = 1.68, cur = { p: V3(.75, 1.68, 8.7), yaw: 0, pitch: 0, fov: 60, lid: 0 }; let from = null, fk = 1, fdur = 1.2;
const baseFov = () => { const a = camera.aspect; return a < 1.15 ? 66 : a < 1.5 ? 58 : 52; };
let W = 0, wt = 0, wlk = 0, bobT = 0, look = { th: 0, ph: 0 }, dragT = -99;
const eyeH = () => IM.H[IM.size] / 100;
// 人（w=0）と犬（w=1）の目の場所。人が見るときは犬が前、犬が見るときは人が前を歩く
function duo(u, w) { const y = heading(u), p = at(u), r = right(y), f = fwd(y), e = eyeH(), k = sm(.05, .95, w); return { y, own: p.clone().addScaledVector(r, .4).addScaledVector(f, lerp(0, .98, k)), dg: p.clone().addScaledVector(r, -.3).addScaledVector(f, lerp(1.95, 0, k)), e }; }
function poseEye(u, w) { const d = duo(u, w), k = sm(0, 1, w), p = d.own.clone().lerp(d.dg, k); p.y = lerp(HU, d.e, k) + Math.sin(bobT * 2) * .012 * wlk * lerp(1, .5 + d.e, k); if (k > .5) p.addScaledVector(fwd(d.y), .0); return { p, yaw: d.y, pitch: lerp(-.2, d.e > .7 ? -.09 : d.e > .4 ? -.05 : .02, k), fov: baseFov() + 11 * k, lid: 0 }; }
const mixPose = (a, b, k) => { let dy = (b.yaw - a.yaw) % (Math.PI * 2); if (dy > Math.PI) dy -= Math.PI * 2; if (dy < -Math.PI) dy += Math.PI * 2; return { p: a.p.clone().lerp(b.p, k), yaw: a.yaw + dy * k, pitch: lerp(a.pitch, b.pitch, k), fov: lerp(a.fov, b.fov, k), lid: lerp(a.lid, b.lid, k) }; };
const lookFrom = (p, t, fov, lid = 0) => { const d = t.clone().sub(p); return { p: p.clone(), yaw: yawOf(d), pitch: Math.atan2(d.y, Math.hypot(d.x, d.z)), fov: fov || baseFov() + 11, lid }; };
const blend = (dur = 1.2) => { from = { ...cur, p: cur.p.clone() }; fk = 0; fdur = REDUCE ? .01 : dur; };

// ---- 1日の場面（5つ・1つ 9〜12秒）。k = 場面の中の進み 0→1。人の場所・ドア・光もここで決める ----
const DS = { sunA: 0, door: 0, ownP: V3(), ownY: 0, own: 1, sit: 0, walk: 0, bowl: 1, food: 0, trail: 0, rings: 0, near: 0, clock: 7.2, dusk: 0 };
const jump = t => Math.abs(Math.sin(t * 7)) * .1;
function dayPose(i, k, t) {
  const e = eyeH(), low = Math.max(.12, e * .55), S = DS; Object.assign(S, { door: 0, own: 1, sit: 0, walk: 0, bowl: 1, food: 0, trail: 0, rings: 0, ownArm: 0, dusk: 0, near: 0 });
  if (i === 0) { const a = sm(.18, .58, k); S.clock = 7; S.dusk = .28; S.walk = a > 0 && a < 1 ? 1 : 0; S.ownP.set(lerp(-1.2, 1.45, a), 0, lerp(4.6, 7.75, a)); S.ownY = lerp(.7, .95, a); S.sit = sm(.62, .74, k); S.ownArm = sm(.74, .84, k); const up = sm(.42, .56, k), p = V3(BED[0] - .05, lerp(low, e, up), BED[1] - .1); return lookFrom(p, V3(lerp(.2, S.ownP.x, sm(.3, .5, k)), lerp(.75, lerp(1.0, .7, S.sit), sm(.3, .5, k)), lerp(5.6, S.ownP.z, sm(.3, .5, k))), 0, 1 - sm(.0, .1, k) + .55 * Math.pow(Math.max(0, 1 - Math.abs(k - .15) / .035), 1)); }
  if (i === 1) { S.clock = 7.5; S.dusk = .15; S.ownP.set(1.72, 0, 4.72); S.ownY = 1.15; const d = sm(.12, .36, k); S.bowl = d; S.food = sm(.2, .5, k); S.ownArm = 1 - d; const g = sm(.42, .62, k); S.near = g; const p = V3(lerp(2.35, 2.52, g), lerp(e, Math.min(e, .3), g), lerp(6.25, 5.62, g)); p.y += g * Math.sin(t * 9) * .012; return lookFrom(p, V3(BOWL[0], lerp(lerp(.95, .1, d), .03, g), BOWL[1]), 0); }
  if (i === 2) { const u = lerp(.275, .86, k), q = duo(u, 1); S.clock = 8; S.walk = 1; S.ownP.copy(q.own); S.ownY = q.y + Math.PI; S.trail = 1; S.door = 1; const p = poseEye(u, 1); p.yaw += Math.sin(k * 14) * .16; p.pitch += Math.sin(k * 22) * .07 - .1 * sm(.3, .4, k) * sm(.5, .42, k); p.p.y -= .3 * e * sm(.31, .37, k) * sm(.49, .42, k); return p; }
  if (i === 3) { const a = sm(.05, .24, k); S.ownP.set(lerp(1.35, 1.57, a), 0, lerp(4.6, 1.2, a)); S.ownY = Math.PI; S.walk = a > 0 && a < 1 ? 1 : 0; S.door = sm(.03, .1, k) * sm(.36, .27, k); S.own = k < .3 ? 1 : 0; S.trail = .55 * sm(.34, .44, k); S.clock = lerp(9, 16.5, sm(.34, .92, k)); S.dusk = sm(.72, 1, k) * .5; const d = sm(.38, .5, k), p = V3(.55, lerp(e, low, d), 6.3); return lookFrom(p, V3(lerp(1.5, .75, d), lerp(1.0, .85, d), 2.5), 0, .3 * sm(.55, .6, k) * sm(.72, .68, k)); }
  const op = sm(.27, .4, k), a = sm(.36, .55, k); S.clock = 17.5; S.dusk = .85; S.rings = sm(.02, .06, k) * sm(.42, .34, k); S.door = op; S.own = k > .25 ? 1 : 0; S.ownP.set(1.57, 0, lerp(1.4, 4.05, a)); S.ownY = 0; S.walk = a > 0 && a < 1 ? 1 : 0; S.sit = sm(.6, .72, k); S.ownArm = sm(.7, .8, k); S.food = 0; S.trail = .5; const w = sm(.1, .2, k), g = sm(.5, .66, k), hop = REDUCE ? 0 : sm(.5, .55, k) * (1 - sm(.92, 1, k) * .5); const p = V3(lerp(.55, 1.45, g) + Math.sin(t * 5) * .09 * hop, lerp(low, e, w) + jump(t) * hop * (.5 + e), lerp(6.3, 5.25, g)); return lookFrom(p, V3(1.52, lerp(.85, lerp(1.15, .85, S.sit), w), Math.max(2.5, S.ownP.z)), 0);
}

// ================= 動かす =================
const LB = { h: v.label('', [0, 0, 0]), d: v.label('', [0, 0, 0], { accent: true }), o1: v.label('ごはん', [BOWL[0], .62, BOWL[1]]), o2: v.label('飼い主のくつ', [2.3, .75, 3.35]), o3: v.label('電柱：よその犬', [POLE[0], 1.0, POLE[1] + .15]), o4: v.label('花だん', [-3.3, .85, -14.6]), o5: v.label('ネコ', [kitty.position.x, .75, kitty.position.z]), o6: v.label('さっき通った犬', [pal.position.x - 1.1, 1.15, pal.position.z]), o7: v.label('ネコの通り道', [1.0, .4, -8.6]), o8: v.label('よその犬の道すじ', [-.9, .3, -16]), o9: v.label('飼い主の道すじ', [1.5, .4, 1.6]) };
let intro = REDUCE ? 0 : 6.4, INT = intro, mode = 'me', sceneI = -1, U = 0, nightK = 0, smellK = 0, odK = 0, ageK = 0, windK = 0, doorK = 0, ins = 1, ballT = 9, colK = 1, blurK = 1, inited = false;
IM.on(e => { if (e === 'mode') { blend(mode === 'hi' || IM.mode === 'hi' ? .9 : 1.5); mode = IM.mode; if (mode === 'iro') ballT = 0; } if (e === 'place') blend(1.5); if (e === 'scene') blend(.7); if (e === 'ball') { ballM[0].color.setHex(IM.BALL[IM.ball].hex); ballT = 0; } if (e === 'skip') intro = 0; });
const ap = (a, b, dt, s) => a + (b - a) * (1 - Math.exp(-dt * s));
v.onFrame((t, dt) => {
  UT.value = t; const day = mode === 'hi', me_ = mode === 'me';
  if (intro > 0) { intro -= dt; if (intro <= 0) { blend(1.7); IM.emit('intro'); } }
  IM.tick(dt); U = IM.u;
  { const tg = IM.dog ? 1 : 0, sp = dt / (REDUCE ? .01 : 1.25); wt = clamp(wt + Math.sign(tg - wt) * Math.min(Math.abs(tg - wt), sp)); W = ease.io(wt); }
  wlk = ap(wlk, (me_ && IM.walk) || (day && DS.walk && sceneI === 2) ? 1 : 0, dt, 6); bobT += dt * (3.4 + 1.6 * W) * (wlk > .05 ? 1 : 0);
  // カメラ
  let P; const vd = day ? 1 : mode === 'me' ? W : 1;
  if (intro > 0) { const k = 1 - intro / INT, q = ease.io(clamp(k * 1.05)); P = lookFrom(V3(lerp(-2.0, -1.05, q), lerp(1.75, 1.0, q), lerp(5.3, 6.15, q)), V3(lerp(.35, .62, q), .92, 8.35), baseFov() - 6); }
  else if (mode === 'me') P = poseEye(U, W);
  else if (mode === 'iro') { P = lookFrom(V3(-.35, .66, -13.05), V3(-.35, .12, -15.0), narrow ? 60 : 46); P.p.x += REDUCE ? 0 : Math.sin(t * .4) * .05; }
  else if (mode === 'nioi') { P = poseEye(IM.PLACE[IM.place].u, 1); const pl = IM.PLACE[IM.place]; P = lookFrom(V3(pl.p[0], Math.max(eyeH(), .3), pl.p[1]), V3(pl.t[0], pl.t[1], pl.t[2]), baseFov() + 11); P.yaw += REDUCE ? 0 : Math.sin(t * .35) * .07; P.p.y += Math.sin(t * 2.2) * .006; }
  else { if (sceneI !== IM.scene) sceneI = IM.scene; P = dayPose(IM.scene, IM.sk, t); }
  if (fk < 1) { fk = Math.min(1, fk + dt / fdur); P = mixPose(from, P, ease.io(fk)); }
  Object.assign(cur, { p: P.p, yaw: P.yaw, pitch: P.pitch, fov: P.fov, lid: P.lid || 0 });
  // 指で見回す（3秒さわらないと、ゆっくり前へもどる）
  if (el.classList.contains('drag')) dragT = t; if (t - dragT > 3) { v.goal.th *= Math.exp(-dt * 1.4); v.goal.ph *= Math.exp(-dt * 1.4); } v.goal.ph = clamp(v.goal.ph, -.7, .7);
  cur.yaw += v.cam.th * 1.15; cur.pitch = clamp(cur.pitch + v.cam.ph * .8, -1.2, 1.2);
  camera.position.copy(cur.p); camera.rotation.set(cur.pitch, cur.yaw, 0, 'YXZ'); if (Math.abs(camera.fov - cur.fov) > .02) { camera.fov = cur.fov; camera.updateProjectionMatrix(); } camera.updateMatrixWorld(true);
  { const z = cur.p.z; inner.visible = z > -1.2; inner.castShadow = z > 2; TREES.castShadow = z < 3.4; for (const m of FAR) m.visible = z < .9; for (const m of YARD) m.visible = z > -7 && z < 6; pal.visible = z < -1.5; kitty.visible = z < -.5; }
  // 人と犬
  const d = duo(U, W), op = owner.userData.part, inIntro = intro > 0 || (fk < .55 && me_ && U < .02 && W < .01);
  if (day) { owner.position.copy(DS.ownP); owner.rotation.y = DS.ownY; owner.visible = !!DS.own; owner.position.y = -.82 * DS.sit; op.armR.rotation.z = .1; owner.userData.walk(t * 6.5, DS.walk ? .5 : 0); if (DS.sit > 0) { op.legL.rotation.x = op.legR.rotation.x = -1.48 * DS.sit; op.legL.rotation.z = -.35 * DS.sit; op.legR.rotation.z = .35 * DS.sit; } else op.legL.rotation.z = op.legR.rotation.z = 0; if (DS.ownArm) { op.armR.rotation.x = -1.15 * DS.ownArm + Math.sin(t * 5) * .12 * DS.ownArm * DS.sit; op.armL.rotation.x = -.95 * DS.ownArm; } op.head.rotation.x = .3 * Math.max(DS.sit, DS.ownArm); me.visible = false; }
  else { const own = inIntro ? V3(.98, 0, 8.45) : d.own, dg = inIntro ? V3(.3, 0, 8.2) : d.dg; owner.position.copy(own); owner.rotation.y = inIntro ? Math.PI * 1.13 : d.y + Math.PI; op.legL.rotation.z = op.legR.rotation.z = 0; op.head.rotation.x = 0; owner.userData.walk(bobT * 1.0, .5 * wlk); owner.visible = (me_ && (inIntro || W > .3)) || false; if (inIntro) { op.armR.rotation.z = .1 + 2.3 * sm(.9, 1.6, INT - intro) * sm(4.2, 3.4, INT - intro); op.armR.rotation.x = Math.sin(t * 7) * .15; } else op.armR.rotation.z = .1; const s = IM.H[IM.size] / 53; me.scale.setScalar(ap(me.scale.x, s, dt, 7)); me.position.copy(dg); me.position.y = (me.userData.lift || 0) * wlk; me.rotation.y = inIntro ? Math.PI * 1.1 : d.y + Math.PI; me.userData.walk(bobT * 2, .5 * wlk); me.visible = me_ && (inIntro || W < .62); }
  me.userData.wag(t * 9, .45); pal.userData.wag(t * 6, .35); pal.userData.part.ears[0].rotation.z = Math.sin(t * .9) > .96 ? .08 : 0;
  { const on = (me_ && !inIntro) || (day && IM.scene === 2); leash.visible = on && wlk > .02; if (leash.visible) { const h = V3(-.22, .82, .1).applyMatrix4(owner.matrixWorld), n = (day || W > .5) ? cur.p.clone().add(V3(0, -.16, 0)).addScaledVector(fwd(cur.yaw), -.02) : me.position.clone().add(V3(0, .5 * me.scale.x, 0)), a = leash.geometry.attributes.position; for (let i = 0; i < 24; i++) { const k = i / 23; a.setXYZ(i, lerp(h.x, n.x, k), lerp(h.y, n.y, k) - Math.sin(k * Math.PI) * .22, lerp(h.z, n.z, k)); } a.needsUpdate = true; } }
  { const s = day ? (IM.scene === 1 && IM.sk > .42 ? 0 : 1) : me_ ? sm(.75, .95, W) : mode === 'nioi' ? 1 : 0; snout.visible = s > .01 && intro <= 0; snout.position.y = lerp(-.26, -.13, s) - (camera.aspect < 1.15 ? .05 : .012) + stripOn * .05 + Math.sin(bobT * 2) * .003 * wlk + (mode === 'nioi' ? Math.sin(t * 24) * .0014 * sm(.2, .8, Math.sin(t * 1.3)) : 0); }
  // ドア・ボール・うつわ・時計
  const near = clamp(1 - Math.abs(cur.p.z - 2.6) / 3.2); doorK = ap(doorK, day ? DS.door : (me_ && near > .12) || (mode === 'nioi' && IM.place === 1) ? 1 : 0, dt, day ? 14 : 3.5); door.rotation.y = doorK * 1.75;
  ballT += dt; balls.forEach((b, i) => { const q = clamp(ballT - .15 - i * .12, 0, 3), h = q < .001 ? 1.6 : Math.abs(Math.cos(q * 5.2)) * Math.exp(-q * 2.2) * 1.2; b.position.y = .125 + (REDUCE ? 0 : h * (q < 2.9 ? 1 : 0)); b.scale.setScalar(ballT < .16 + i * .12 && ballT < 1 ? .001 : 1); });
  bowl.position.y = day && IM.scene === 1 ? lerp(.92, 0, DS.bowl) : 0; bowl.position.x = BOWL[0] - (day && IM.scene === 1 ? .32 * (1 - DS.bowl) : 0); { const h = day ? DS.clock : 10.15; hH.rotation.z = -h / 12 * Math.PI * 2; hM.rotation.z = -(h % 1) * Math.PI * 2; }
  rings.forEach((m, i) => { const q = (t * .75 + i / 5) % 1, on = day ? DS.rings : 0; m.visible = on > .02; if (!m.visible) return; m.scale.setScalar(.15 + q * 1.5); m.position.z = 2.62 + q * 1.8; m.material.opacity = on * (1 - q) * .85; });
  // 光
  ins = ap(ins, clamp((cur.p.z - 1.7) / 1.4), dt, 4); nightK = ap(nightK, mode === 'iro' && IM.night ? 1 : 0, dt, 3); const N = nightK, dusk = day ? DS.dusk : 0, hr = day ? DS.clock : 10.2, az = lerp(-1.05, .55, (hr - 7) / 10.5), alt = day ? Math.sin(clamp((hr - 5.4) / 13.2, .1, .92) * Math.PI) * .9 : .82, sd = V3(-Math.cos(az * .55) * .85, Math.max(.36, alt), .22 - az * .28).normalize();
  if (day && IM.scene === 4) sd.set(-.9, .34, .1).normalize(); SK.sun.value.copy(sd); SK.night.value = N; SK.dusk.value = dusk * (1 - N);
  const c = cur.p.clone().addScaledVector(fwd(cur.yaw), 6.5); c.y = 0; c.x = Math.round(c.x * 4) / 4; c.z = Math.round(c.z * 4) / 4; v.sun.target.position.copy(c); v.sun.position.copy(sd).multiplyScalar(38).add(c); v.sun.color.setRGB(1, lerp(.94, .62, dusk), lerp(.83, .32, dusk)).lerp(new THREE.Color(.5, .62, 1), N); v.sun.intensity = lerp(lerp(3.3, 2.6, dusk), .42, N);
  v.hemi.color.setHex(0xcfe3f5); v.hemi.groundColor.setHex(0x8d8468); v.hemi.intensity = lerp(lerp(1.5, 1.35, ins) * lerp(1, .75, dusk), .17, N); room.intensity = 5.2 * ins * lerp(1, 1.5, dusk); lampL.intensity = N * 9; scene.fog.color.setRGB(lerp(.55, .009, N), lerp(.7, .014, N), lerp(.82, .03, N)).lerp(new THREE.Color(.9, .5, .3), dusk * .6);
  // 目の計算
  const cmp = mode === 'iro'; colK = ap(colK, IM.fCol ? 1 : 0, dt, 7); blurK = ap(blurK, IM.fBlur ? 1 : 0, dt, 7); smellK = ap(smellK, mode === 'nioi' ? 1 : 0, dt, 2.6); odK = ap(odK, mode === 'nioi' ? 1 : day ? Math.max(DS.food, DS.trail) * .8 : 0, dt, 2.4); ageK = ap(ageK, IM.age, dt, 6); windK = ap(windK, day ? (IM.scene === 2 ? .35 : 0) : IM.wind, dt, 4);
  E.uCol.value = colK; E.uNight.value = N; E.uSmell.value = smellK; E.uExp.value = lerp(.95, 1.22, ins); PU.uDog.value = intro > 0 ? 0 : vd; PU.uSplit.value = cmp && fk > .5 ? IM.split : -1; PU.uR.value = blurK * IM.DET / 2 * renderer.getPixelRatio() * (cmp ? 1 : .85) * (1 + (day ? DS.near * 2.4 : 0)); PU.uLid.value = cur.lid;
  od.U.uK.value = odK; od.U.uAge.value = ageK; od.U.uW.value = windK; stripOn = ap(stripOn, me_ && intro <= 0 ? 1 : 0, dt, 5);
  // 名札
  const inI = intro > 0 && INT - intro > .7; eH.visible = eD.visible = inI; if (inI) { const e = eyeH(); eH.position.set(.62, HU, 8.42); eD.position.set(.62, e, 8.42); eH.rotation.y = eD.rotation.y = .32; LB.h.p.set(.42, HU + .13, 8.35); LB.d.p.set(-.12, e + (IM.size ? .24 : .16), 8.1); LB.h.set('人の目 約' + IM.HU + 'cm'); LB.d.set('犬の目 約' + IM.H[IM.size] + 'cm'); } LB.h.show = LB.d.show = inI;
  const ni = mode === 'nioi' && fk > .8, pl = IM.place; LB.o1.show = false; LB.o2.show = ni && pl === 0; LB.o9.show = ni && pl === 0; LB.o3.show = ni && pl === 1; LB.o7.show = LB.o5.show = ni && (pl === 1 || pl === 2); LB.o8.show = ni && pl === 2; LB.o4.show = LB.o6.show = ni && pl === 2;
  if (!inited) { inited = true; IM.ready = true; IM.emit('ready'); }
});
if (REDUCE) { intro = 0; }
window.__t = Object.assign(window.__t || {}, { v, IM, tri: () => tris, calls: () => renderer.info.render.calls, odor: od.n, st: () => ({ mode, W, U, intro, p: cur.p.toArray().map(x => +x.toFixed(2)), yaw: +cur.yaw.toFixed(2) }), skip() { intro = 0; fk = 1; IM.emit('intro'); }, now() { fk = 1; } });
