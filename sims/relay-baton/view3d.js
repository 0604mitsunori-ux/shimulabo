// リレーのバトンパス：主役の3D（①4人のリレーを見る ②目印と速さを変える ③止まって渡す/走りながら渡す ④自分のチーム）
// 走る速さ・受け渡しの場所・タイムは index.html の window.RB が計算する。ここは絵だけ（1の長さ＝1m）。外の画像は読まない。
import { THREE, createView } from '../../assets/three/sim3d.js';
import { lerp, clamp } from '../../assets/three/anim3d.js';

const RB = window.RB, $ = id => document.getElementById(id), REDUCE = RB.reduce, el = $('view3d'), narrow = matchMedia('(max-width:640px)').matches, PI = Math.PI;
const V3 = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), smooth = (a, b, x) => { const k = clamp((x - a) / (b - a)); return k * k * (3 - 2 * k); };
let seed = 7; const rnd = () => { seed = (seed * 16807) % 2147483647; return seed / 2147483647; };
const v = createView(el, { views: { a: { tgt: [0, 1, 0], dist: 12, th: 0, ph: .2 } }, bg: 0xbfe0f2, near: .1, far: 1600, minDist: 2, maxDist: 400, shadows: true, fog: [70, 330] });
const { scene, renderer, camera, cam, goal } = v; renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = 1.06;
scene.fog.color.set(0xd3e6ef); v.hemi.color.set(0xe9f4ff); v.hemi.groundColor.set(0xb79f7c); v.hemi.intensity = 1.55; v.sun.color.set(0xfff0d6); v.sun.intensity = 2.5; v.sun.shadow.normalBias = .03; v.sun.shadow.bias = -.0006;

// ================= 共通の部品 =================
const tex = (w, h, f) => { const c = document.createElement('canvas'); c.width = w; c.height = h; f(c.getContext('2d'), w, h); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t; };
const X = (x = 0, y = 0, z = 0, rx = 0, ry = 0, rz = 0, sx = 1, sy = sx, sz = sx) => new THREE.Matrix4().compose(V3(x, y, z), new THREE.Quaternion().setFromEuler(new THREE.Euler(rx, ry, rz)), V3(sx, sy, sz));
function merge(parts) { let n = 0; const G = parts.map(([g, c, m]) => { g = g.index ? g.toNonIndexed() : g; if (m) g.applyMatrix4(m); n += g.attributes.position.count; return [g, new THREE.Color(c)]; }); const P = new Float32Array(n * 3), N = new Float32Array(n * 3), C = new Float32Array(n * 3); let k = 0; for (const [g, c] of G) { P.set(g.attributes.position.array, k * 3); N.set(g.attributes.normal.array, k * 3); for (let i = 0; i < g.attributes.position.count; i++) C.set([c.r, c.g, c.b], (k + i) * 3); k += g.attributes.position.count; } const o = new THREE.BufferGeometry(); o.setAttribute('position', new THREE.BufferAttribute(P, 3)); o.setAttribute('normal', new THREE.BufferAttribute(N, 3)); o.setAttribute('color', new THREE.BufferAttribute(C, 3)); return o; }
const cyl = (a, b, h, s = 12) => new THREE.CylinderGeometry(a, b, h, s), box = (a, b, c) => new THREE.BoxGeometry(a, b, c), cap = (r, l, s = 12) => new THREE.CapsuleGeometry(r, l, 4, s), sph = (r, s = 16) => new THREE.SphereGeometry(r, s, Math.round(s * .7));
const VC = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .78 }), flat = (c, o = {}) => new THREE.MeshStandardMaterial({ color: c, roughness: .95, ...o });

// ================= トラック：直線2つと半円2つ。s＝走った距離、o＝外がわへのずれ =================
const TRK = { 200: { Ls: 40, R: (200 - 80) / (2 * PI), LW: 1.05, n: 6, lap: 200 }, 400: { Ls: 84.39, R: 36.8, LW: 1.22, n: 8, lap: 400 } };
let K = TRK[200];
function pt(s, o = 0, q = K) {
  const { Ls, R } = q, Lc = PI * R; s = ((s % q.lap) + q.lap) % q.lap; const r = R + o;
  if (s < Lc) { const a = s / R; return { x: Ls / 2 + r * Math.sin(a), z: r * Math.cos(a), hx: Math.cos(a), hz: -Math.sin(a), c: 1 }; }
  s -= Lc; if (s < Ls) return { x: Ls / 2 - s, z: -r, hx: -1, hz: 0, c: 0 };
  s -= Ls; if (s < Lc) { const a = s / R; return { x: -Ls / 2 - r * Math.sin(a), z: -r * Math.cos(a), hx: -Math.cos(a), hz: Math.sin(a), c: 1 }; }
  s -= Lc; return { x: -Ls / 2 + s, z: r, hx: 1, hz: 0, c: 0 };
}
function strip(q, s0, s1, o1, o2, y, m, y2 = y) { const n = Math.max(1, Math.ceil(Math.abs(s1 - s0) / 1.2)), P = [], I = [], U = []; for (let i = 0; i <= n; i++) { const s = lerp(s0, s1, i / n), a = pt(s, o1, q), b = pt(s, o2, q); P.push(a.x, y, a.z, b.x, y2, b.z); U.push(s / 4, o1 / 4, s / 4, o2 / 4); if (i < n) I.push(i * 2, i * 2 + 1, i * 2 + 2, i * 2 + 1, i * 2 + 3, i * 2 + 2); } const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(U, 2)); g.setIndex(I); g.computeVertexNormals(); const k = new THREE.Mesh(g, m); k.receiveShadow = true; return k; }
const noise = (base, dots, n = 5200) => { const t = tex(512, 512, (c, w) => { c.fillStyle = base; c.fillRect(0, 0, w, w); for (let i = 0; i < n; i++) { c.fillStyle = dots[i % dots.length]; const s = 1 + rnd() * 4; c.fillRect(rnd() * w, rnd() * w, s, s * (.4 + rnd())); } }); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = 4; return t; };
const LANE = q => q.LW * 1.5 - .3, WHITE = flat(0xffffff);   // 主役は2レーンのまん中を走る

// ---- 空と雲・遠くの山 ----
{ const m = new THREE.ShaderMaterial({ side: THREE.BackSide, depthWrite: false, fog: false, vertexShader: 'varying vec3 d;void main(){d=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}', fragmentShader: 'varying vec3 d;void main(){float y=max(normalize(d).y,0.);vec3 c=mix(vec3(.80,.90,.95),vec3(.22,.50,.80),smoothstep(0.,.55,y));gl_FragColor=vec4(c,1.);\n#include <colorspace_fragment>\n}' }); const o = new THREE.Mesh(new THREE.SphereGeometry(900, 32, 16), m); o.renderOrder = -9; scene.add(o);
  const ct = tex(256, 128, g => { for (let i = 0; i < 26; i++) { const x = 40 + rnd() * 176, y = 62 + rnd() * 26 - Math.abs(x - 128) * .1, r = 14 + rnd() * 24, q = g.createRadialGradient(x, y, 0, x, y, r); q.addColorStop(0, 'rgba(255,255,255,.55)'); q.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = q; g.fillRect(0, 0, 256, 128); } });
  for (let i = 0; i < 11; i++) { const a = i / 11 * 6.28 + rnd() * .4, s = new THREE.Sprite(new THREE.SpriteMaterial({ map: ct, fog: false, depthWrite: false, opacity: .9 })); s.scale.set(190 + rnd() * 120, 70 + rnd() * 30, 1); s.position.set(Math.cos(a) * 620, 110 + rnd() * 130, Math.sin(a) * 620); s.renderOrder = -8; scene.add(s); }
  [[430, 58, 0x9fbccb, 1], [330, 34, 0x86a894, 3]].forEach(([R, h, c, k]) => { const P = [], I = [], n = 150; for (let i = 0; i <= n; i++) { const a = i / n * 6.2832, y = h * (.42 + .25 * Math.sin(a * 5 + k) + .2 * Math.sin(a * 11 + k * 2) + .08 * Math.sin(a * 27)); P.push(Math.sin(a) * R, -8, Math.cos(a) * R, Math.sin(a) * R, Math.max(3, y), Math.cos(a) * R); if (i < n) I.push(i * 2, i * 2 + 2, i * 2 + 1, i * 2 + 1, i * 2 + 2, i * 2 + 3); } const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setIndex(I); scene.add(new THREE.Mesh(g, new THREE.MeshBasicMaterial({ color: c, side: THREE.DoubleSide, fog: false }))); }); }

// ---- 観客（体と頭をまとめて描く） ----
function crowd(list, parent, far) { const b = new THREE.InstancedMesh(far ? new THREE.CylinderGeometry(.13, .23, .9, 6, 1, true) : new THREE.CapsuleGeometry(.2, .5, 2, 7), new THREE.MeshStandardMaterial({ roughness: .9 }), list.length), h = new THREE.InstancedMesh(far ? new THREE.IcosahedronGeometry(.16, 0) : new THREE.SphereGeometry(.14, 7, 5), new THREE.MeshStandardMaterial({ roughness: .8 }), list.length), c = new THREE.Color(); list.forEach((p, i) => { const s = p[3] || 1; b.setMatrixAt(i, X(p[0], p[1] + .75 * s, p[2], 0, 0, 0, s, s * 1.25, s)); h.setMatrixAt(i, X(p[0], p[1] + 1.38 * s, p[2], 0, 0, 0, s)); b.setColorAt(i, c.set([0xffffff, 0xe8574a, 0x3f7fc4, 0xf2c14b, 0x58a06a, 0xe9e2d2, 0x8b6fb8][Math.floor(rnd() * 7)])); h.setColorAt(i, c.set([0x3a2c24, 0x2b211c, 0xf0c7a0, 0xe04a3f, 0xffffff][Math.floor(rnd() * 5)])); }); parent.add(b, h); }

// ================= 会場（学校の200mトラック／陸上競技場の400mトラック） =================
const venue = {};
function build(lap) {
  const q = TRK[lap], g = new THREE.Group(), sc = lap === 200, W = q.n * q.LW - .3, half = q.Ls / 2 + q.R; scene.add(g);
  const gt = sc ? noise('#d9bd92', ['rgba(190,150,104,.35)', 'rgba(240,220,184,.4)', 'rgba(150,120,88,.18)']) : noise('#6fa35a', ['rgba(88,146,70,.5)', 'rgba(140,184,104,.35)']); gt.repeat.set(90, 90);
  const gr = new THREE.Mesh(new THREE.PlaneGeometry(900, 900), flat(0xffffff, { map: gt })); gr.rotation.x = -PI / 2; gr.receiveShadow = true; g.add(gr);
  if (sc) { const t2 = noise('#7fae64', ['rgba(96,146,76,.5)', 'rgba(160,196,120,.35)']); t2.repeat.set(1, 1); g.add(strip(q, 0, lap, W + 14, W + 200, .012, flat(0xffffff, { map: t2 }))); }
  const tt = sc ? noise('#c99763', ['rgba(170,120,74,.35)', 'rgba(228,190,140,.4)'], 3800) : noise('#b9553f', ['rgba(150,58,42,.35)', 'rgba(222,120,96,.3)'], 5200); g.add(strip(q, 0, lap, -.3, W, .01, flat(0xffffff, { map: tt })));
  for (let i = 0; i <= q.n; i++) { const o = i * q.LW - .3; g.add(strip(q, 0, lap, o - .035, o + .035, .018, WHITE)); }
  g.add(strip(q, -.09, .09, -.3, W, .02, WHITE));
  const people = [];
  if (sc) {
    // 校舎・木・テント・旗
    const wt = tex(256, 128, (c, w, h) => { c.fillStyle = '#efe9dc'; c.fillRect(0, 0, w, h); for (let y = 0; y < 3; y++) for (let x = 0; x < 8; x++) { c.fillStyle = '#7da7bd'; c.fillRect(8 + x * 31, 14 + y * 40, 23, 20); c.fillStyle = '#fff'; c.fillRect(18 + x * 31, 14 + y * 40, 2, 20); } }); wt.wrapS = THREE.RepeatWrapping; wt.repeat.set(3, 1);
    const sb = new THREE.Mesh(box(96, 14, 12), [flat(0xe4ddcf), flat(0xe4ddcf), flat(0xb9b2a4), flat(0xb9b2a4), flat(0xffffff, { map: wt }), flat(0xffffff, { map: wt })]); sb.position.set(-6, 7, -82); g.add(sb);
    const ck = new THREE.Mesh(merge([[box(12, 20, 13), 0xe9e2d4, X(0, 10, 0)], [box(13, 1, 14), 0x9f7f63, X(0, 20.4, 0)], [cyl(2.2, 2.2, .4, 28), 0xffffff, X(0, 16, 6.6, PI / 2)], [box(.25, 1.6, .2), 0x22303a, X(0, 16.7, 6.9)], [box(1.2, .25, .2), 0x22303a, X(.5, 16, 6.9)]]), VC); ck.position.set(-6, 0, -82); g.add(ck);
    const poles = []; for (let i = 0; i < 9; i++) { const s = 34 + i * 16.5; poles.push(pt(s, 27, q)); }
    const tp = poles.map((p, i) => [p.x, p.z, Math.atan2(p.hx, p.hz)]), T = []; tp.forEach(([x, z, a], i) => { const col = [0xffffff, 0xe85b4d, 0xffffff, 0x3f86c9][i % 4], M0 = new THREE.Matrix4().makeRotationY(a).setPosition(x, 0, z); const ad = (ge, c, m) => T.push([ge, c, m.premultiply(M0)]); [[-2, -3.4], [2, -3.4], [-2, 3.4], [2, 3.4]].forEach(([u, w]) => ad(cyl(.05, .05, 2.4, 6), 0x9aa3ab, X(u, 1.2, w))); const rf = new THREE.CylinderGeometry(.1, 3.35, 1.1, 4); rf.rotateY(PI / 4); ad(rf, col, X(0, 2.95, 0, 0, 0, 0, 1, 1, 1.6)); ad(box(4.6, .22, 7.4), col, X(0, 2.35, 0)); for (let j = 0; j < 14; j++) { const lx = (rnd() - .5) * 3, lz = (rnd() - .5) * 6, w = V3(lx, 0, lz).applyMatrix4(M0); people.push([w.x, 0, w.z, .8 + rnd() * .25]); } }); const tm = new THREE.Mesh(merge(T), VC); tm.castShadow = true; g.add(tm);
    for (let i = 0; i < 70; i++) { const p = pt(30 + rnd() * 145, 21 + rnd() * 2.4, q); people.push([p.x, 0, p.z, .62 + rnd() * .3]); }
    // 旗：まん中のポールから外へ
    const N = 8, per = 26, fl = new THREE.InstancedMesh(new THREE.BufferGeometry().setAttribute('position', new THREE.Float32BufferAttribute([-.3, 0, 0, .3, 0, 0, 0, -.62, 0], 3)), new THREE.MeshBasicMaterial({ side: THREE.DoubleSide }), N * per), fc = new THREE.Color(); let k = 0; for (let i = 0; i < N; i++) { const a = i / N * 2 * PI + .2, ex = Math.cos(a) * 34, ez = Math.sin(a) * 20; for (let j = 0; j < per; j++) { const u = (j + .5) / per, y = lerp(11, 4.6, u) - Math.sin(u * PI) * 2.1; fl.setMatrixAt(k, X(ex * u, y, ez * u, 0, -Math.atan2(ez, ex), 0)); fl.setColorAt(k++, fc.set([0xe5463c, 0xffffff, 0x2f7fcf, 0xf5c93f, 0x3f9c5c][(i + j) % 5])); } } g.add(fl);
    const po = new THREE.Mesh(cyl(.09, .12, 11.4, 8), flat(0xc9ced2)); po.position.y = 5.7; po.castShadow = true; g.add(po);
    const TN = 46, tr1 = new THREE.InstancedMesh(cyl(.22, .32, 3, 7), flat(0x7c5b40), TN), tr2 = new THREE.InstancedMesh(new THREE.IcosahedronGeometry(2.3, 1), flat(0xffffff), TN * 2); for (let i = 0; i < TN; i++) { const p = pt(i / TN * 200, 40 + rnd() * 14, q), s = .8 + rnd() * .7; tr1.setMatrixAt(i, X(p.x, 1.5 * s, p.z, 0, 0, 0, s)); for (let j = 0; j < 2; j++) { tr2.setMatrixAt(i * 2 + j, X(p.x + (j ? 1.1 : -.3), (4 + j * .9) * s, p.z + (j ? .6 : 0), rnd(), rnd() * 6, 0, s * (j ? .75 : 1))); tr2.setColorAt(i * 2 + j, fc.set([0x6e9d4e, 0x86ab52, 0x5c8d4a, 0xc79a3f, 0xb9713a][Math.floor(rnd() * 5)])); } } g.add(tr1, tr2);
  } else {
    // 競技場：芝の線・スタンド・照明
    for (let i = -5; i < 5; i++) if (i % 2) { const m = new THREE.Mesh(new THREE.PlaneGeometry(9, 64), flat(0x7fb466)); m.rotation.x = -PI / 2; m.position.set(i * 9 + 4.5, .006, 0); m.receiveShadow = true; g.add(m); }
    const a = flat(0xaab6c0), b = flat(0xd8dee3), o0 = W + 14; g.add(strip(q, 0, lap, o0, o0, 0, b, 2)); for (let i = 0; i < 9; i++) { const o = o0 + i * 1.5, y = 2 + i * .75; g.add(strip(q, 0, lap, o, o + 1.5, y, i % 3 ? b : a)); g.add(strip(q, 0, lap, o + 1.5, o + 1.5, y, a, y + .75)); for (let s = rnd() * 2; s < 400; s += 2.2 + rnd() * 3.2) { const p = pt(s, o + .7, q); people.push([p.x, y - .35, p.z, 1]); } }
    for (const [x, z] of [[-1, -1], [1, -1], [-1, 1], [1, 1]]) { const m = new THREE.Mesh(merge([[cyl(.5, .8, 34, 8), 0xc3cbd2, X(0, 17, 0)], [box(9, 6, .8), 0xe9eef2, X(0, 35, 0)]]), VC); m.position.set(x * (half + 20), 0, z * 66); m.lookAt(0, 0, 0); m.rotation.x = 0; m.rotation.z = 0; g.add(m); }
  }
  crowd(people, g, !sc); g.visible = false; return venue[lap] = { g, q };
}

// ================= 走る人（関節：もも・ひざ・肩・ひじ・上体・頭） =================
const HIP = .9, L1 = .43, L2 = .47, A1 = .28, A2 = .3, SH = .47, SW = .2;
function runner({ shirt, pants = 0x27364a, band = null, no = 0, hair = 0x2d211b, skin = 0xeabb92 }) {
  const g = new THREE.Group(), hip = new THREE.Group(), up = new THREE.Group(), M = (ge, p, x = 0, y = 0, z = 0) => { const m = new THREE.Mesh(ge, VC); m.position.set(x, y, z); m.castShadow = true; p.add(m); return m; }; g.add(hip); hip.add(up);
  M(merge([[cap(.15, .2, 14), shirt, X(0, .3, 0, 0, 0, 0, 1.12, 1, .74)], [cap(.075, .26, 10), shirt, X(0, SH - .015, 0, 0, 0, PI / 2)], [cap(.142, .06, 14), pants, X(0, .05, 0, 0, 0, 0, 1.1, 1, .82)], [cyl(.05, .058, .14, 10), skin, X(0, SH + .1, .01, .15)]]), up);
  if (no) { const t = tex(128, 96, (c, w, h) => { c.fillStyle = '#fff'; c.fillRect(0, 0, w, h); c.fillStyle = '#14202c'; c.font = '900 84px sans-serif'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText(no, w / 2, h / 2 + 5); }); const m = new THREE.MeshStandardMaterial({ map: t, roughness: .9 }); for (const s of [1, -1]) { const b = new THREE.Mesh(new THREE.PlaneGeometry(.21, .16), m); b.position.set(0, .31, s * .118); b.rotation.y = s > 0 ? 0 : PI; up.add(b); } }
  const head = M(merge([[sph(.112, 18), skin, X(0, .1, 0, 0, 0, 0, .9, 1.1, .98)], [new THREE.SphereGeometry(.119, 18, 9, 0, PI * 2, 0, PI * .54), hair, X(0, .115, -.012, -.32, 0, 0, .93, 1.08, 1)], [sph(.026, 8), skin, X(.102, .09, 0)], [sph(.026, 8), skin, X(-.102, .09, 0)], [sph(.02, 6), skin, X(0, .085, .112)], [sph(.014, 6), 0x1c1714, X(.038, .115, .101)], [sph(.014, 6), 0x1c1714, X(-.038, .115, .101)], ...(band ? [[new THREE.TorusGeometry(.109, .016, 6, 22), band, X(0, .152, 0, PI / 2 - .12, 0, 0, .92, 1, 1.4)], [box(.03, .16, .012), band, X(.02, .09, -.13, .5, 0, .2)], [box(.03, .14, .012), band, X(-.02, .1, -.13, .7, 0, -.2)]] : [])]), up, 0, SH + .14, .015);
  const leg = s => { const a = new THREE.Group(); a.position.set(s * .085, 0, 0); hip.add(a); M(merge([[cap(.074, L1 - .13, 10), skin, X(0, -L1 / 2, 0)], [cyl(.082, .092, .24, 12), pants, X(0, -.11, 0)], [sph(.062, 10), skin, X(0, -L1, 0)]]), a); const b = new THREE.Group(); b.position.y = -L1; a.add(b); M(merge([[cyl(.058, .036, L2 - .1, 10), skin, X(0, -(L2 - .1) / 2, -.006)], [sph(.054, 8), skin, X(0, -.1, -.022, 0, 0, 0, .9, 1.6, .9)], [cyl(.04, .04, .09, 8), 0xffffff, X(0, -L2 + .1, 0)], [cap(.043, .15, 8), 0xf4f6f8, X(0, -L2 + .045, .05, PI / 2, 0, 0, 1, 1, .95)], [box(.084, .024, .25), 0xe5463c, X(0, -L2 + .012, .05)]]), b); return { a, b }; };
  const arm = s => { const a = new THREE.Group(); a.position.set(s * SW, SH, 0); up.add(a); M(merge([[cap(.043, A1 - .08, 9), skin, X(0, -A1 / 2, 0)], [cyl(.058, .062, .15, 10), shirt, X(0, -.06, 0)], [sph(.06, 10), shirt, X(0, 0, 0)]]), a); const b = new THREE.Group(); b.position.y = -A1; a.add(b); M(merge([[cyl(.04, .03, A2 - .08, 9), skin, X(0, -(A2 - .08) / 2, 0)], [sph(.042, 10), skin, X(0, -A2 + .05, 0, 0, 0, 0, .7, 1.2, 1)], [cap(.011, .05, 5), skin, X(-s * .012, -A2 + .05, .045, .5)]]), b); return { a, b }; };
  return { g, hip, up, head, lL: leg(1), lR: leg(-1), aL: arm(1), aR: arm(-1), phi: rnd() * 6, k: 0 };   // 前＝+Z なので、左手は +X
}
const COLR = [0x2f6fd0, 0xf08a24, 0x1f9d63, 0x7a52c7], HAIR = [0x2d211b, 0x1f1a17, 0x4a3323, 0x2a1f1a];
const T1 = COLR.map((c, i) => runner({ shirt: c, band: 0xffffff, no: i + 1, hair: HAIR[i], skin: [0xeabb92, 0xf0c6a0, 0xe2ad82, 0xecc09a][i] }));
const T2 = COLR.map((c, i) => runner({ shirt: 0x7b8794, pants: 0x3b3f45, band: 0xe5463c, no: i + 1, hair: HAIR[3 - i], skin: [0xe2ad82, 0xeabb92, 0xf0c6a0, 0xe6b48a][i] }));
[...T1, ...T2].forEach(r => { r.g.visible = false; scene.add(r.g); });
const discs = [...T1, ...T2].map((r, i) => { const m = new THREE.Mesh(new THREE.CircleGeometry(1, 28), new THREE.MeshBasicMaterial({ color: i < 4 ? COLR[i] : 0x5b6672, transparent: true, opacity: .55, depthWrite: false })); m.rotation.x = -PI / 2; m.visible = false; scene.add(m); return m; });

// 2つの骨でできた腕を、目標へのばす（ひじは前にしか曲がらない）
const q1 = V3(), q2 = V3(), qu = new THREE.Quaternion(), UPV = V3(0, 1, 0);
function reach(r, A, target, w) { if (w <= .001) return; r.up.updateWorldMatrix(true, false); q1.copy(target); r.up.worldToLocal(q1); q1.sub(A.a.position); const D = clamp(Math.hypot(q1.y, q1.z), .16, A1 + A2 - .035 - .01), l2 = A2 - .04, al = Math.atan2(q1.z, -q1.y), a1 = Math.acos(clamp((A1 * A1 + D * D - l2 * l2) / (2 * A1 * D), -1, 1)), fx = PI - Math.acos(clamp((A1 * A1 + l2 * l2 - D * D) / (2 * A1 * l2), -1, 1)); A.a.rotation.x = lerp(A.a.rotation.x, -(al - a1), w); A.b.rotation.x = lerp(A.b.rotation.x, -fx, w); A.a.rotation.z = lerp(A.a.rotation.z, clamp(q1.x / .6, -.3, .3), w); }
// 走るかたち。k=速さの割合、acc=加速、roll=カーブの内がわへのかたむき、ready=待つかまえ
function pose(r, k, acc, roll, ready) {
  const p = r.phi, L = (o, f) => { const s = Math.sin(f), F = k * (.24 + .84 * s), Kn = .1 * (1 - k) + k * (.22 + 1.6 * Math.pow(Math.max(0, Math.cos(f - .22)), 1.15)); return [F, Kn]; };
  let [fl, kl] = L(0, p), [fr, kr] = L(0, p + PI); fl = lerp(fl, .62, ready); kl = lerp(kl, .75, ready); fr = lerp(fr, -.38, ready); kr = lerp(kr, .42, ready);
  r.lL.a.rotation.x = -fl; r.lL.b.rotation.x = kl; r.lR.a.rotation.x = -fr; r.lR.b.rotation.x = kr;
  const h = Math.max(L1 * Math.cos(fl) + L2 * Math.cos(fl - kl), L1 * Math.cos(fr) + L2 * Math.cos(fr - kr)); r.hip.position.y = h + .035 * k * Math.abs(Math.sin(p + .9));
  r.up.rotation.x = .05 + .09 * k + clamp(acc * .062, -.16, .42) + ready * .42; r.up.rotation.y = -.13 * k * Math.sin(p); r.hip.rotation.z = roll; r.head.rotation.x = -(r.up.rotation.x) * .8; r.head.rotation.y = 0;
  const sw = (A, f, s) => { A.a.rotation.x = -(k * (.05 + 1.02 * Math.sin(f)) - ready * .25 * s); A.a.rotation.z = s * .1; A.b.rotation.x = -lerp(.3, 1.55 + .25 * Math.sin(f), Math.max(k, ready * .7)); }; sw(r.aL, p + PI, 1); sw(r.aR, p, -1);
}

// ================= バトン・目印・ゾーンなど =================
const batM = new THREE.MeshStandardMaterial({ color: 0xe5322d, roughness: .3, emissive: 0x7a0f0c }), batG = merge([[cyl(.024, .024, .3, 16), 0xffffff, X()], [cyl(.0246, .0246, .05, 16), 0xfff2b0, X(0, .11, 0)], [cyl(.0246, .0246, .05, 16), 0xfff2b0, X(0, -.11, 0)]]); batM.vertexColors = true;
const baton = [0, 1].map(() => { const m = new THREE.Mesh(batG, batM); m.castShadow = true; scene.add(m); return m; });
const softT = tex(64, 64, g => { const q = g.createRadialGradient(32, 32, 0, 32, 32, 32); q.addColorStop(0, 'rgba(255,240,190,1)'); q.addColorStop(.4, 'rgba(255,210,90,.45)'); q.addColorStop(1, 'rgba(255,190,60,0)'); g.fillStyle = q; g.fillRect(0, 0, 64, 64); });
const halo = [0, 1].map(() => { const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: softT, transparent: true, depthWrite: false, depthTest: false, blending: THREE.AdditiveBlending })); s.renderOrder = 5; scene.add(s); return s; });
let zones = new THREE.Group(); scene.add(zones); const zMat = new THREE.MeshBasicMaterial({ color: 0xffd23c, transparent: true, opacity: .46, depthWrite: false }), zEdge = flat(0xf0b400), zBase = flat(0xffffff);
const TN = 900, tiles = [0, 1].map(() => { const m = new THREE.InstancedMesh(new THREE.PlaneGeometry(.62, .46).rotateX(-PI / 2), new THREE.MeshBasicMaterial({ transparent: true, opacity: .82, depthWrite: false }), TN); m.frustumCulled = false; m.renderOrder = 1; scene.add(m); m.setColorAt(0, new THREE.Color(1, 1, 1)); return m; });
const FN = 70, feet = new THREE.InstancedMesh(new THREE.CircleGeometry(.5, 14).rotateX(-PI / 2), new THREE.MeshBasicMaterial({ transparent: true, opacity: .95 }), FN); feet.frustumCulled = false; scene.add(feet); feet.setColorAt(0, new THREE.Color());
const tape = new THREE.Mesh(merge([[box(1, .012, .12), 0xff2f92, X()], [cyl(.0, .13, .34, 14), 0xff2f92, X(.72, .42, 0, PI)], [cyl(.012, .012, .3, 6), 0xff2f92, X(.72, .15, 0)]]), VC); scene.add(tape);
const wedge = new THREE.Mesh(new THREE.PlaneGeometry(1, 1).rotateX(-PI / 2), new THREE.MeshBasicMaterial({ color: 0x2f6fd0, transparent: true, opacity: .5, depthWrite: false })); wedge.renderOrder = 2; scene.add(wedge);
const heat = x => { const c = new THREE.Color(), a = [[.45, 0xd7263d], [.68, 0xf58a1f], [.84, 0xffd23c], [.97, 0x25b36b]]; if (x <= a[0][0]) return c.set(a[0][1]); for (let i = 1; i < 4; i++) if (x <= a[i][0]) return c.set(a[i - 1][1]).lerp(new THREE.Color(a[i][1]), (x - a[i - 1][0]) / (a[i][0] - a[i - 1][0])); return c.set(a[3][1]); };
const L = (t, o) => v.label(t, [0, 0, 0], o), nameA = ['1走', '2走', '3走', '4走'].map(t => L(t)), nameB = ['1走', '2走', '3走', '4走'].map(t => L(t)), lGap = L('', { accent: true }), lMark = L('目印'), lIn = L('ゾーンの入口'), lOut = L('ゾーンの出口'), lBase = L('基準線'), lT = [L('走りながら渡す', { accent: true }), L('止まって渡す')];
[...nameA, ...nameB, ...lT].forEach(l => l.up = 1); const allL = [...nameA, ...nameB, lGap, lMark, lIn, lOut, lBase, ...lT];

// ================= 計算の結果を場面にする =================
let so = 0, sims = [], lanes = [0, 0], zList = [], ver = -1; const off = i => (i % 2 ? .17 : -.17);   // 1・3走は内がわ（右手）、2・4走は外がわ（左手）
const P = (tm, s, o = 0) => pt(s + so, lanes[tm] + o);
function rebuild() {
  ver = RB.ver; const p = RB.P(), lap = p.lap; if (!venue[lap]) build(lap); for (const k in venue) venue[k].g.visible = +k === lap; K = TRK[lap]; const pr = RB.tab === 1; sims = [RB.sim, RB.sim2].filter(Boolean);
  so = 0; if (pr) so = lap - p.zone[1] - (lap === 200 ? 7 : 28); const l0 = LANE(K); lanes = [l0, l0 + K.LW];
  zones.traverse(o => { if (o.geometry) o.geometry.dispose(); }); scene.remove(zones); zones = new THREE.Group(); scene.add(zones); zList = pr ? [0] : [1, 2, 3].map(i => i * p.D);
  const w = K.LW / 2, o1 = lanes[0] - w, o2 = lanes[sims.length - 1] + w; zList.forEach(b => { const s = b + so; zones.add(strip(K, s - p.zone[0], s + p.zone[1], o1 + .04, o2 - .04, .021, zMat)); for (const [x, m, h] of [[-p.zone[0], zEdge, .09], [p.zone[1], zEdge, .09], [0, zBase, .05]]) zones.add(strip(K, s + x - h, s + x + h, o1, o2, .026, m)); });
  sims.forEach((q, ti) => { const im = tiles[ti], m = new THREE.Matrix4(), end = q.o.end, st = q.B[0], step = .5, n = Math.min(TN, Math.floor((end - st) / step)); let j = 0; for (let i = 0; i < n; i++) { const s = st + (i + .5) * step; while (j < q.n - 1 && q.B[j] < s) j++; const a = P(ti, s); m.makeRotationY(Math.atan2(-a.hz, a.hx)); m.setPosition(a.x, .03 + Math.floor((s + so) / K.lap) * .004, a.z); im.setMatrixAt(i, m); im.setColorAt(i, heat(q.G[j] / p.V)); } im.userData = { st, step, n }; im.instanceMatrix.needsUpdate = true; im.instanceColor.needsUpdate = true; }); tiles[1].visible = sims.length > 1;
  // 足のうら（足長）で目印までを数える
  const M = RB.M, n = Math.min(FN, Math.round(M / p.foot)), m = new THREE.Matrix4(); feet.visible = tape.visible = pr; if (pr) { for (let i = 0; i < n; i++) { const a = P(0, -p.zone[0] - (i + .5) * p.foot, -.16); m.makeRotationY(Math.atan2(-a.hz, a.hx)); m.scale(V3(p.foot * .96, 1, p.foot * .42)); m.setPosition(a.x, .034, a.z); feet.setMatrixAt(i, m); feet.setColorAt(i, new THREE.Color(i % 10 === 9 ? 0xff2f92 : i % 2 ? 0xffffff : 0xcfe6ff)); } feet.count = n; feet.instanceMatrix.needsUpdate = true; feet.instanceColor.needsUpdate = true; const a = P(0, -p.zone[0] - M); tape.position.set(a.x, .035, a.z); tape.rotation.y = Math.atan2(a.hx, a.hz); }
  const H = p.h / 1.7; [...T1, ...T2].forEach(r => r.g.userData.s = H); T1.forEach((r, i) => r.g.visible = i < sims[0].o.R.length); T2.forEach(r => r.g.visible = sims.length > 1);
}

// ================= 毎コマ：走る人とバトン =================
const at = (a, x) => { const i = clamp(x, 0, a.length - 1), j = Math.floor(i), k = Math.min(a.length - 1, j + 1); return a[j] + (a[k] - a[j]) * (i - j); };
const meet = V3(), hA = V3(), hB = V3(), dirM = V3(), foc = { s: 0, x: 0, z: 0, hx: 1, hz: 0 }; let lastT = 0;
function team(ti, T, dt, big) {
  const q = sims[ti], R = ti ? T2 : T1, p = RB.P(), x = T / q.dt, over = RB.tab === 1 ? RB.way !== 1 : true, H = p.h / 1.7, near = q.ev.find(e => T < e.t2 + .5) || null, ei = q.ev.indexOf(near); let cur = 0; q.ev.forEach(e => { if (T >= e.t2) cur++; });
  R.forEach((r, i) => {
    if (i >= q.o.R.length) return; const s = at(q.S[i], x), w = at(q.W[i], x), acc = (at(q.W[i], x + 4) - at(q.W[i], x - 4)) / (8 * q.dt), a = P(ti, s, off(i)); r.s = s; r.w = w;
    r.g.position.set(a.x, 0, a.z); r.g.rotation.y = Math.atan2(a.hx, a.hz); r.g.scale.setScalar(H * big); const Vm = q.o.R[i].V, k = clamp(w / (Vm * .9)); r.k += (k - r.k) * Math.min(1, dt * 14 + .001);
    const f = lerp(2.6, 4.3, clamp(w / Vm)); r.phi += PI * f * dt * (w > .2 ? 1 : 0); const wait = i > 0 && w < .3 && i === cur + 1 ? 1 : 0; r.rd = (r.rd || 0) + (Math.max(wait, i > 0 && i === cur + 1 && w < 2 ? 1 - w / 2 : 0) - (r.rd || 0)) * Math.min(1, dt * 9 + .001);
    pose(r, r.k, w > .3 ? acc : 0, a.c ? -Math.atan(w * w / (K.R * 9.8)) * .85 : 0, q.o.mode === 'stop' ? r.rd * .25 : r.rd); if (r.rd > .3) r.head.rotation.y = (i % 2 ? 1 : -1) * 2.0 * smooth(.3, .8, r.rd);
  });
  // うでをのばして渡す
  const B = baton[ti]; let hold = cur, bl = 0; if (near && ei + 1 < R.length) {
    const a = R[ei], b = R[ei + 1], stp = q.o.mode === 'stop', wB = smooth(near.t1 - (stp ? .9 : .34), near.t1 - .06, T) * (1 - smooth(near.t2, near.t2 + .24, T)), wA = smooth(near.t1 - .22, near.t1 - .01, T) * (1 - smooth(near.t2 - .04, near.t2 + .2, T)); bl = clamp((T - near.t1) / (near.t2 - near.t1));
    if (wB > 0 || wA > 0) {
      const ma = P(ti, lerp(a.s, b.s, .5) + (big - 1) * .4), hy = (over ? 1.2 : .86) * H * big; meet.set(ma.x, hy, ma.z); dirM.set(ma.hx, 0, ma.hz); const ty = over ? .35 : .75; a.g.updateWorldMatrix(true, true); b.g.updateWorldMatrix(true, true); const hd = .09 * H * big;
      hA.copy(meet).addScaledVector(dirM, -hd); hA.y -= hd * ty; hB.copy(meet).addScaledVector(dirM, hd); hB.y += hd * ty; const ra = ei % 2 ? a.aL : a.aR, rb = ei % 2 ? b.aR : b.aL; reach(a, ra, hA, wA); reach(b, rb, hB, wB);
    }
  }
  // バトン：持っている手につける。渡す間は2つの手のまん中へ
  const hand = i => { const r = R[i], A = i % 2 ? r.aL : r.aR; A.b.updateWorldMatrix(true, false); q1.set(0, -A2 + .035, .02).applyMatrix4(A.b.matrixWorld); q2.set(0, .35, 1).transformDirection(A.b.matrixWorld); return [q1.clone(), q2.clone()]; };
  hold = near && T >= near.t1 && T < near.t2 ? ei : cur; const h1 = hand(Math.min(hold, q.o.R.length - 1)); let bp = h1[0], bd = h1[1]; if (bl > 0 && bl < 1) { const h2 = hand(ei + 1), k = smooth(.12, .88, bl); bp = h1[0].lerp(h2[0], k); q2.copy(dirM); q2.y = over ? .35 : .75; q2.normalize(); bd = h1[1].lerp(q2, smooth(0, .25, bl)).lerp(h2[1], smooth(.75, 1, bl)).normalize(); }
  else if (near && T < near.t1 && T > near.t1 - .22) { q2.copy(dirM); q2.y = over ? .35 : .75; bd.lerp(q2.normalize(), smooth(near.t1 - .22, near.t1, T)).normalize(); }
  B.position.copy(bp).addScaledVector(bd, .07 * H * big * (bl > 0 && bl < 1 ? Math.abs(1 - bl * 2) : 1)); B.quaternion.setFromUnitVectors(UPV, bd); B.scale.setScalar(H * big * 1.25); B.visible = true; const pass = near && T > near.t1 - .1 && T < near.t2 + .1; halo[ti].position.copy(B.position); const hs = (pass ? .72 : .5) * big * (big > 1 ? 1.5 : 1); halo[ti].scale.setScalar(lerp(halo[ti].scale.x, hs, .15)); halo[ti].material.opacity = pass ? .62 : .36;
  const td = tiles[ti].userData, bs = at(q.B, x); tiles[ti].count = clamp(Math.floor((bs - td.st) / td.step), 0, td.n);
  return { bs, near, ei, cur, over };
}

// ================= カメラ =================
const C = { tx: 0, ty: 1, tz: 0, th: 0, ph: .2, dist: 12, key: '' }; let offTh = 0, offPh = 0, zoomK = 1, setD = 12, intro = REDUCE ? 1 : 0;
const near2 = (a, b) => { while (a - b > PI) a -= 2 * PI; while (a - b < -PI) a += 2 * PI; return a; };
function camera2(dt, m, info) {
  const p = RB.P(), T = RB.T; let mode = RB.cam, fs = info.bs, two = sims.length > 1, d2 = two ? info.bs - info.bs2 : 0; const e = info.near; if (two && mode !== 'top') fs = info.bs - Math.min(d2, 14) * (mode === 'auto' ? .22 : .5);
  const prac = RB.tab === 1; if (prac && T < (e ? e.t1 : 0)) { const a = T1[0].s, b = T1[1].s; fs = b - Math.min(b - a, 9) * .42; } else if (e && T > e.t1 - 2.5 && T < e.t1 && !two) fs = lerp(fs, (T1[info.ei].s + T1[info.ei + 1].s) / 2, smooth(e.t1 - 2.5, e.t1 - .8, T) * .9);
  if (mode === 'auto') { const cl = e && T > e.t1 - 1.5 && T < e.t2 + .55; mode = two ? 'front' : prac ? 'side' : cl ? 'close' : 'chase'; if (prac && e && T > e.t1 - .28 && T < e.t2 + .3) mode = 'close'; }
  const a = P(0, fs, two ? K.LW / 2 : 0); foc.s = fs; let th, ph, dist, ty = .98 * p.h / 1.7, tx = a.x, tz = a.z; const back = Math.atan2(-a.hx, -a.hz), side = Math.atan2(-a.hz, a.hx);
  if (mode === 'top') { tx = 0; tz = 0; ty = 0; ph = 1.38; th = narrow ? PI / 2 : 0; dist = (p.lap === 200 ? (narrow ? 76 : 96) : (narrow ? 143 : 178)); }
  else if (mode === 'side') { th = near2(side, 0) - .12; ph = .13; dist = narrow ? 6.9 : prac ? 12.5 : 11.5; ty = narrow ? 1.05 : 1.1; }
  else if (mode === 'close') { th = near2(back, side) * .34 + side * .66; ph = .12; dist = narrow ? 3.7 : 4.9; ty = 1.02 * p.h / 1.7; }
  else if (mode === 'front') { th = near2(back + PI, side) * .74 + side * .26; ph = .2; dist = (narrow ? 6.4 : 7.6) + Math.min(d2, 16) * .16; ty = 1.1; }
  else { th = near2(back, side) * .6 + side * .4; ph = .2; dist = (narrow ? 6.6 : 9.4) + (two ? Math.min(d2, 16) * (narrow ? .62 : .5) + 1.6 : 0); ty = 1.1; }
  if (intro < 1) { const k = smooth(0, 1, intro); intro = Math.min(1, intro + dt / 3); dist = lerp(dist * 2.1, dist, k); ph = lerp(.5, ph, k); th -= (1 - k) * .9; }
  const drag = el.classList.contains('drag'); if (Math.abs(goal.dist - setD) > 1e-6) zoomK = clamp(zoomK * goal.dist / setD, .4, 2.4); if (C.key !== mode + RB.tab) { if (!drag) { offTh = offPh = 0; if (C.key) zoomK = 1; } C.key = mode + RB.tab; }
  th = near2(th, C.th); const jump = Math.hypot(tx - C.tx, tz - C.tz) > (mode === 'top' || C.top ? 1e9 : 28), r = C.first === undefined || jump ? 1 : 1 - Math.exp(-dt * (mode === 'close' ? 5 : 3.2)); C.first = 1; C.top = mode === 'top' || (C.top && Math.abs(C.dist - dist) > 6);
  const vx = foc.lx === undefined || jump ? 0 : tx - foc.lx, vz = foc.lz === undefined || jump ? 0 : tz - foc.lz; if (foc.mode === mode && Math.hypot(vx, vz) < 3) { C.tx += vx; C.tz += vz; } foc.lx = tx; foc.lz = tz; foc.mode = mode;   // 走る人と同じだけ動かしてから、ずれをなめらかに直す
  C.tx += (tx - C.tx) * r; C.ty += (ty - C.ty) * r; C.tz += (tz - C.tz) * r; C.th += (th - C.th) * r; C.ph += (ph - C.ph) * r; C.dist += (dist - C.dist) * r;
  if (drag) { offTh = goal.th - C.th; offPh = goal.ph - C.ph; } const sw = REDUCE || mode === 'top' ? 0 : Math.sin(m * .5) * .05, t1 = C.th + offTh + (drag ? 0 : sw), p1 = clamp(C.ph + offPh, .03, 1.5), dd = C.dist * zoomK;
  goal.tgt.set(C.tx, C.ty, C.tz); cam.tgt.copy(goal.tgt); goal.th = cam.th = t1; goal.ph = cam.ph = p1; goal.dist = cam.dist = setD = dd; const nr = mode === 'top' ? 20 : .1; if (camera.near !== nr) { camera.near = nr; camera.updateProjectionMatrix(); }
  const far = mode === 'top'; scene.fog.near = far ? 900 : 70; scene.fog.far = far ? 1600 : 330; const S = far ? (p.lap === 200 ? 48 : 95) : 15, sc = v.sun.shadow.camera; if (sc.right !== S) { sc.left = sc.bottom = -S; sc.right = sc.top = S; sc.near = 1; sc.far = 260; sc.updateProjectionMatrix(); } v.sun.target.position.copy(goal.tgt); v.sun.position.set(C.tx - 30, 62, C.tz + 38); return mode;
}

// ================= 名札（文字の枠・ボタン・ほかの名札と重ならないようにずらす） =================
const PRI = [lGap, ...lT, ...nameA, lMark, ...nameB, lIn, lOut, lBase], hudE = $('rbHud'), goE = $('rbGo'), zE = el.querySelector('.zoom'), SZ = new Map(), wv = V3();
function layout() {
  const w = el.clientWidth, h = el.clientHeight, bx = [[hudE.offsetLeft, hudE.offsetTop, hudE.offsetWidth, hudE.offsetHeight], [goE.offsetLeft - goE.offsetWidth / 2, goE.offsetTop, goE.offsetWidth, goE.offsetHeight], [zE.offsetLeft, zE.offsetTop, zE.offsetWidth, zE.offsetHeight]]; camera.updateMatrixWorld();
  for (const l of PRI) { if (!l.show) continue; wv.copy(l.p).project(camera); if (wv.z > 1 || Math.abs(wv.x) > .97 || Math.abs(wv.y) > .97) continue; const tx = l.el.textContent; let z = SZ.get(l.el); if (!z || z[2] !== tx) { l.el.style.display = ''; z = [l.el.offsetWidth, l.el.offsetHeight, tx]; SZ.set(l.el, z); } const x0 = (wv.x + 1) / 2 * w - z[0] / 2, y0 = (1 - wv.y) / 2 * h - z[1] * 1.1, x = clamp(x0, 6, w - z[0] - 6); let ok = false; for (const o of l === lGap ? [0, 1, 2] : l.up ? [0, -1, -2] : [0, -1, 1, -2, 2]) { const y = y0 + o * (z[1] + 4); if (y < 4 || y + z[1] > h - 4) continue; if (bx.some(q => x < q[0] + q[2] + 4 && x + z[0] + 4 > q[0] && y < q[1] + q[3] + 3 && y + z[1] + 3 > q[1])) continue; bx.push([x, y, z[0], z[1]]); if (o || x !== x0) { wv.set((x + z[0] / 2) / w * 2 - 1, 1 - (y + z[1] * 1.1) / h * 2, wv.z).unproject(camera); l.p.copy(wv); } ok = true; break; } if (!ok) l.show = false; }
}
v.onFrame((t, dt) => {
  if (ver !== RB.ver) rebuild(); RB.tick(dt); const T = RB.T, dT = clamp(T - lastT, 0, .1); lastT = T; const topV = RB.cam === 'top', big = lerp(1, RB.P().lap === 200 ? 3.4 : 5.6, topV ? 1 : 0), H = RB.P().h / 1.7;
  const i1 = team(0, T, dT, big); let i2 = null; if (sims.length > 1) i2 = team(1, T, dT, big); else { baton[1].visible = halo[1].visible = false; } halo[1].visible = sims.length > 1; i1.bs2 = i2 ? i2.bs : 0;
  const mode = camera2(dt, t, i1), pr = RB.tab === 1, p = RB.P(); allL.forEach(l => l.show = false);
  discs.forEach((m, i) => { const r = i < 4 ? T1[i] : T2[i - 4]; m.visible = topV && r.g.visible; if (m.visible) { m.position.set(r.g.position.x, .05, r.g.position.z); m.scale.setScalar(p.lap === 200 ? 1.9 : 3.2); } });
  const lab = (l, r, tx) => { l.show = true; l.set(tx); l.at(r.g.position.x, (r.hip.position.y + .98) * H * big, r.g.position.z); };
  if (sims.length > 1) { lab(lT[0], T1[i1.cur], '走りながら渡す'); lab(lT[1], T2[i2.cur], '止まって渡す'); T1.forEach((r, i) => { if (i !== i1.cur && topV) lab(nameA[i], r, (i + 1) + '走'); }); }
  else if (pr) { lab(nameA[0], T1[0], '前の走者'); lab(nameA[1], T1[1], '次の走者'); }
  else T1.forEach((r, i) => { if (topV || Math.abs(r.s - i1.bs) < 30) lab(nameA[i], r, (i + 1) + '走'); });
  // とどく長さ・目印・ゾーン
  const e = i1.near, gap = i1.ei >= 0 && T1[i1.ei + 1] ? T1[i1.ei + 1].s - T1[i1.ei].s : 99, L0 = RB.sim.o.L, before = e && T < e.t1; wedge.visible = !!e && sims.length < 2 && !topV && T < e.t2 && gap < 7; if (wedge.visible) { const a = P(0, T1[i1.ei].s + L0 / 2); wedge.position.set(a.x, .045, a.z); wedge.rotation.y = Math.atan2(-a.hz, a.hx); wedge.scale.set(L0, 1, .5); wedge.material.color.set(gap <= L0 + .03 ? 0x25d07a : COLR[i1.ei]); }
  if (wedge.visible && T > e.t1 - 3) { const a = P(0, (T1[i1.ei].s + T1[i1.ei + 1].s) / 2); lGap.show = before && mode !== 'close'; lGap.set('あいだ ' + gap.toFixed(1) + 'm'); lGap.at(a.x, -.12, a.z); }
  if (pr && mode !== 'close') { const a = P(0, -p.zone[0] - RB.M, .7); lMark.show = true; lMark.set('目印 ' + Math.round(RB.M / p.foot * 2) / 2 + '足長'); lMark.at(a.x, .62, a.z); }
  if (mode !== 'close' && sims.length < 2) { const z = pr ? 0 : e ? zList[i1.ei] : null; if (z !== null && !(topV && !pr && false)) for (const [l, x] of [[lIn, -p.zone[0]], [lOut, p.zone[1]], [lBase, 0]]) { const a = P(0, z + x, topV ? 5 : .75); l.show = topV ? l !== lBase : Math.abs(z + x - foc.s) < 22; l.at(a.x, .1, a.z); } }
  zMat.opacity = topV ? .85 : .46; feet.visible = tape.visible = pr; tiles.forEach((m, i) => { m.material.opacity = topV ? 1 : .82; }); layout();
});
rebuild(); RB.ready = true; RB.emit('ready');
window.__t = Object.assign(window.__t || {}, { v, T1, tri: () => renderer.info.render.triangles, calls: () => renderer.info.render.calls });
