// 満員電車 3D：本物の体つきの人を、大勢いっぺんに出すしくみ。
// 体と頭の形は少しの種類を使いまわし、姿勢（骨の向き）は1人ずつ計算して、表にしてGPUにわたす。形は身長1.75m・正面 +z・足もと y=0
import { THREE, V3, clamp, lerp, rng } from '../../assets/cine/core.js';
import { onMat } from '../../assets/cine/sky.js';
import { person, frame, flesh, field, nets, garment, weights, hand, head, headGeo, faceAt, ball, cone, PAR, Q, handQ } from '../../assets/cine/figure.js';
import { rbox, tube, lathe, mtx } from '../../assets/cine/mats.js';
export const BN = Object.keys(PAR), NB = BN.length, PI = Math.PI, TAU = PI * 2;
const ix = n => BN.indexOf(n), ss = (a, b, x) => { x = clamp((x - a) / (b - a)); return x * x * (3 - 2 * x); };
// 部品をまとめて1つの形にする。pt=色の種類（0肌 1上着 2ズボン 3くつ 4髪 5そのままの色 6シャツ 7小物）
function pack(L) {
  let nv = 0, ni = 0; for (const p of L) { nv += p.g.attributes.position.count; ni += p.g.index ? p.g.index.count : p.g.attributes.position.count; }
  const P = new Float32Array(nv * 3), N = new Float32Array(nv * 3), C = new Float32Array(nv * 3), T = new Float32Array(nv), SI = new Float32Array(nv * 4), SW = new Float32Array(nv * 4), I = nv > 65535 ? new Uint32Array(ni) : new Uint16Array(ni), v = V3(), nm = new THREE.Matrix3(), k = new THREE.Color(); let a = 0, b = 0;
  for (const p of L) {
    const g = p.g, A = g.attributes, n = A.position.count, si = A.skinIndex, sw = A.skinWeight, cc = A.color; if (p.m) nm.getNormalMatrix(p.m); k.set(p.c ?? 0xffffff);
    for (let i = 0; i < n; i++) { v.fromBufferAttribute(A.position, i); if (p.m) v.applyMatrix4(p.m); v.toArray(P, (a + i) * 3); v.fromBufferAttribute(A.normal, i); if (p.m) v.applyMatrix3(nm); v.normalize().toArray(N, (a + i) * 3); const j = (a + i) * 3; C[j] = cc ? cc.getX(i) : k.r; C[j + 1] = cc ? cc.getY(i) : k.g; C[j + 2] = cc ? cc.getZ(i) : k.b; T[a + i] = p.pt; for (let q = 0; q < 4; q++) { SI[(a + i) * 4 + q] = si ? si.getComponent(i, q) : q ? 0 : p.b; SW[(a + i) * 4 + q] = sw ? sw.getComponent(i, q) : q ? 0 : 1; } }
    if (g.index) for (let i = 0; i < g.index.count; i++) I[b++] = a + g.index.getX(i); else for (let i = 0; i < n; i++) I[b++] = a + i; a += n;
  }
  const g = new THREE.BufferGeometry(), F = (n, d, s) => g.setAttribute(n, new THREE.BufferAttribute(d, s)); F('position', P, 3); F('normal', N, 3); F('tint', C, 3); F('pt', T, 1); F('si', SI, 4); F('sw', SW, 4); g.setIndex(new THREE.BufferAttribute(I, 1)); return g;
}
// 縦横にならんだあみ目を、まびく（顔・髪）
function thin(g, nc, sc, sr, keep = 0) { const P = g.attributes.position, H = g.attributes.color, w = nc + 1, nr = P.count / w, C = [], R = []; for (let i = 0; i < nc; i += sc) C.push(i); C.push(nc); for (let i = 0; i < nr - 1; i += (keep && i > keep[0] && i < keep[1] ? keep[2] : sr)) R.push(i); R.push(nr - 1); const p = [], c = [], I = []; for (const r of R) for (const q of C) { const k = r * w + q; p.push(P.getX(k), P.getY(k), P.getZ(k)); if (H) c.push(H.getX(k), H.getY(k), H.getZ(k)); } const m = C.length; for (let i = 0; i < R.length - 1; i++) for (let j = 0; j < m - 1; j++) { const a = i * m + j, b = a + m; I.push(a, a + 1, b, b, a + 1, b + 1); } const o = new THREE.BufferGeometry(); o.setAttribute('position', new THREE.Float32BufferAttribute(p, 3)); if (H) o.setAttribute('color', new THREE.Float32BufferAttribute(c, 3)); o.setIndex(I); o.computeVertexNormals(); return o; }
const GR = { f: [.72, .85, .5], sp: .03, th: [.4, .45, .35], op: .8 };
const gap = y => lerp(-.03, .0095, ss(.855, .825, y));
// 体（服・くつ・手・首）。res=細かさ
export function bodyGeo(v, res) {
  const R = frame(v), f1 = field(flesh(R)), base = (x, y, z) => { const d = f1(x, y, z); return y > .1 && y < .86 && Math.abs(x) < .05 ? Math.max(d, gap(y) - Math.abs(x)) : d; }, L = [];
  L.push({ g: weights(R, nets(base, [-.125, 1.36, -.15], [.125, 1.59, .1], Math.min(.016, res * .7))), pt: 0 });
  for (const w of v.wear) { const g = garment(R, base, w, res); L.push({ g, pt: w.legs || w.part === 'pants' ? 2 : 1 }); if (g.collar) L.push({ g: g.collar, pt: w.cw ? 6 : 1, c: 0xe8e8e8 }); }
  const S = []; for (const [s, n] of [[1, 'L'], [-1, 'R']]) { const x = R.J['foot' + n][0]; S.push(cone([x, .046, -.036], [x, .058, .0], .043, .043, .03), cone([x, .058, .0], [x + s * .01, .036, .105], .043, .038, .04), ball([x + s * .008, .031, .125], [.047, .030, .072], .03), cone([x, .06, -.028], [x, .1, -.022], .043, .042, .025), cone([x, .012, -.05], [x + s * .008, .012, .14], .037, .043, .01)); }
  const sf = field(S); L.push({ g: weights(R, nets((x, y, z) => { const a = sf(x, y, z), b = Math.max(-y, y - .098 + .02 * Math.exp(-(((z - .03) / .03) ** 2))), h = clamp(.5 + .5 * (a - b) / .012); return lerp(b, a, h) + .012 * h * (1 - h); }, [-.24, -.02, -.13], [.24, .19, .23], Math.max(.012, res * .55))), pt: 3 });
  for (const [s, n] of [[1, 'L'], [-1, 'R']]) { const g = hand(s, GR, null, { glove: 1, res: Math.max(.0056, res * .27) }).children[0].geometry, q = new THREE.Quaternion().setFromUnitVectors(V3(0, -1, 0), V3(s * R.ad[0], R.ad[1], 0).normalize()), m = new THREE.Matrix4().compose(V3(...R.J['hand' + n]), q, V3(1, 1, 1)); L.push({ g, m, pt: 0, b: ix('hand' + n) }); (v.hm ||= {})[n] = m; }
  return pack(L);
}
// 前髪：ひたいの上に、ふさにわかれた毛をたらす（形は髪型ごと）
function bangs(style, f, lod) {
  const nx = lod ? 30 : 48, ny = lod ? 6 : 7, P = [], C = [], I = [], w = nx + 1, K = { short: [15.7, .95, 8, .16], bob: [14.45, .35, 11, .02], long: [15.0, .7, 7, .10], pony: [14.8, .75, 9, -.12], bun: [15.1, .9, 7, .14] }[style] || [15.6, .9, 8, .1];
  for (let i = 0; i <= ny; i++) for (let j = 0; j <= nx; j++) { const a0 = lerp(-1.14, 1.14, j / nx), t = i / ny, lk = clamp(.5 + .34 * Math.sin(a0 * K[2] * 1.7 + .6) + .24 * Math.sin(a0 * K[2] * 3.9 + 2) + .12 * Math.sin(a0 * K[2] * 7.1), 0, 1), part = style === 'long' ? 2.1 * Math.exp(-(((a0 - .32) / .24) ** 2)) : style === 'bun' ? 1.6 * Math.exp(-(((a0 + .38) / .2) ** 2)) : 0, yb = K[0] + K[1] * (1 - lk) + part - 1.0 * ss(.75, 1.14, Math.abs(a0)), y1 = 18.3 - 2.2 * ss(.55, 1.14, Math.abs(a0)), y = lerp(y1, Math.min(yb, y1 - .3), t), a = a0 + K[3] * t * t, p = faceAt(y, a, { f }), k = Math.hypot(p[0] + 3, p[2]), o = lerp(.95, .30, Math.pow(t, .8)) + .16 * lk * (1 - Math.abs(t - .5)) + (lod ? .26 : 0); P.push(...toH([p[0] + (p[0] + 3) / k * o, y, p[2] + p[2] / k * o])); const c = .80 + .25 * lk - .12 * t; C.push(c, c, c); }
  for (let i = 0; i < ny; i++) for (let j = 0; j < nx; j++) { const a = i * w + j, b = a + w; I.push(a, b, a + 1, b, b + 1, a + 1); } const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(C, 3)); g.setIndex(I); g.computeVertexNormals(); return g;
}
const HS = [.0107, .0119, .0107], toH = p => [p[2] * HS[0], (p[1] - 2.2) * HS[1], (p[0] + .6) * HS[2]], HEAD = mtx(0, 1.532 - .012, -.004, 0, 0, 0, 1.04);
// 頭（顔・目・まゆ・耳・髪）
export function headG(o, lod) {
  const L = [], b = ix('head'), f = o.sex === 'f', put = (g, pt, c, m) => L.push({ g, pt, c, b, m: m ? HEAD.clone().multiply(m) : HEAD }), K = lod ? 1 : 0; put(thin(headGeo({ f, skin: o.skin }), 128, K ? 8 : 4, K ? 4 : 2, K ? 0 : [11, 38, 1]), 0);
  for (const s of [-1, 1]) {
    const R = .0131, at = toH([6.12, 11.62, s * 3.1]), M = (rx, ry = s * .05) => mtx(at[0], at[1], at[2], rx, ry, 0), ring = [0, .17, .19, .44, .50, .9, 1.35], col = [0x040303, 0x040303, 0x3a1d0c, 0x5a3014, 0xe9e3da, 0xf3eee6, 0xd9b8ac], P = [], C = [], I = [], n = K ? 8 : 14, k = new THREE.Color();
    ring.forEach((a, i) => { k.set(col[i]); for (let j = 0; j <= n; j++) { const q = j / n * TAU; P.push(Math.sin(a) * Math.cos(q) * R, Math.sin(a) * Math.sin(q) * R, Math.cos(a) * R); C.push(k.r, k.g, k.b); } }); for (let i = 0; i < ring.length - 1; i++) for (let j = 0; j < n; j++) { const a = i * (n + 1) + j, d = a + n + 1; I.push(a, d, a + 1, d, d + 1, a + 1); }
    const e = new THREE.BufferGeometry(); e.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); e.setAttribute('color', new THREE.Float32BufferAttribute(C, 3)); e.setIndex(I); e.computeVertexNormals(); put(e, 5, 0xffffff, M(0)); const op = o.shut ? .12 : .8;
    put(new THREE.SphereGeometry(R * 1.05, K ? 8 : 16, K ? 3 : 7, 0, TAU, 0, PI / 2), 0, 0xf0e2dc, M(lerp(.10, -.36, op))); put(new THREE.SphereGeometry(R * 1.035, K ? 8 : 16, K ? 3 : 6, 0, TAU, PI / 2, PI / 2), 0, 0xf4e6e0, M(lerp(.0, .21, op)));
    if (!K) put(tube(Array.from({ length: 7 }, (_, i) => { const a = lerp(-1.1, 1.1, i / 6); return [Math.sin(a) * R * 1.09, 0, Math.cos(a) * R * 1.09]; }), .0009, { seg: 10, rad: 4 }), 5, 0x17100e, M(lerp(.10, -.36, op)));
    const w = []; for (let i = 0; i <= 5; i++) { const z = s * lerp(1.35, 5.0, i / 5), y = 13.35 + (f ? .5 : .32) * Math.sin(PI * Math.pow(i / 5, .7)) - (i > 3 ? (i - 3) * .15 : 0); let a = 0, d = 1.4; for (let k = 0; k < 14; k++) { const m = (a + d) / 2; Math.abs(faceAt(y, m, { f })[2]) < Math.abs(z) ? a = m : d = m; } w.push(toH([faceAt(y, a, { f })[0] + .02, y, z])); } put(tube(w, k => (f ? .0018 : .003) * Math.pow(Math.sin(PI * clamp(.12 + k * .86)), .7), { seg: K ? 5 : 12, rad: K ? 3 : 5 }), 4, 0xb8b8b8);
    const E = field([ball([s * .0745, .092, -.012], [.009, .032, .02], .008, [0, 1, -.22]), ball([s * .0725, .068, -.004], [.008, .012, .009], .012), ball([s * .083, .096, -.006], [.0065, .021, .0115], .004, [0, 1, -.22], { sub: 1 })]); put(nets(E, [s > 0 ? .058 : -.098, .045, -.045], [s > 0 ? .098 : -.058, .135, .02], K ? .0075 : .0045), 0, 0xf6e6e0);
  }
  if (o.style !== 'none') { const H = head({ sex: o.sex, skin: 0xe0a987, hair: { style: o.style, color: 0x2a1c16 } }).children.filter(m => m.geometry?.attributes.hs), h = H[0].geometry; put(thin(h, 110, 5, 2), 4, undefined, K ? mtx(0, -.0012, 0, 0, 0, 0, 1.012) : null); if (H[1]) put(H[1].geometry, 4); put(bangs(o.style, f, K), 4); }
  if (o.beard) put(new THREE.SphereGeometry(.03, 10, 6), 4, 0xffffff, mtx(0, .01, .05));
  return pack(L);
}
// 小物：めがね・マスク・ぼうし（頭）、スマホ・本（右手）、前にかかえるかばん・背中のかばん（むね）
export const GEAR = {
  glass: () => [...[-1, 1].flatMap(s => [{ g: new THREE.TorusGeometry(.0205, .0016, 5, 20), m: mtx(s * .0332, .1125, .087, .05, s * .16, 0, 1.12, .86, 1) }, { g: tube([[s * .056, .116, .084], [s * .072, .114, .05], [s * .078, .108, -.01]], .0014, { seg: 8, rad: 4 }) }]), { g: tube([[-.011, .1165, .0905], [0, .119, .0925], [.011, .1165, .0905]], .0014, { seg: 6, rad: 4 }) }].map(p => ({ ...p, pt: 7, b: ix('head'), m: p.m ? HEAD.clone().multiply(p.m) : HEAD })),
  mask: () => { const g = new THREE.SphereGeometry(1, 20, 10, PI * .5 - 1.12, 2.24, PI * .5 - .62, 1.18), p = g.attributes.position; for (let i = 0; i < p.count; i++) { const x = p.getX(i), y = p.getY(i), z = p.getZ(i); p.setXYZ(i, x * .069, .047 + y * .062, .018 + z * (.078 + .012 * Math.exp(-(x * x * 9 + (y - .15) ** 2 * 7)))); } g.computeVertexNormals(); return [{ g, m: HEAD, pt: 7, b: ix('head') }, ...[-1, 1].map(s => ({ g: tube([[s * .062, .062, .052], [s * .075, .075, .02], [s * .082, .094, -.012], [s * .076, .055, -.004], [s * .060, .028, .046]], .0011, { seg: 12, rad: 4 }), m: HEAD, pt: 7, b: ix('head') }))]; },
  cap: () => [{ g: new THREE.SphereGeometry(.094, 24, 9, 0, TAU, 0, 1.5), m: HEAD.clone().multiply(mtx(0, .135, -.014, -.10, 0, 0, .96, 1.02, 1.10)), pt: 7, b: ix('head') }, { g: new THREE.SphereGeometry(.075, 18, 5, 0, PI, 0, .55), m: HEAD.clone().multiply(mtx(0, .078, .055, .18, 0, 0, 1.7, .95, 2.1)), pt: 7, b: ix('head'), c: 0xcfcfcf }],
  phone: hm => { const at = (m, pt, c, g) => ({ g, m: hm.R.clone().multiply(m), pt, c, b: ix('handR') }); return [at(mtx(.004, -.088, .034, 0, 0, .05), 5, 0x17191d, rbox(.0745, .152, .0085, .004, 2)), at(mtx(.004, -.088, .0387, 0, 0, .05), 5, 0x9fd6ee, new THREE.PlaneGeometry(.067, .141))]; },
  sack: () => [{ g: rbox(.27, .34, .125, .05, 3), m: mtx(0, 1.17, .205, .06), pt: 7, b: ix('chest') }, { g: rbox(.20, .15, .04, .018, 2), m: mtx(0, 1.10, .272, .06), pt: 7, c: 0xc4c4c4, b: ix('chest') }, ...[-1, 1].map(s => ({ g: tube([[s * .085, 1.32, .16], [s * .10, 1.445, .075], [s * .105, 1.462, -.02], [s * .10, 1.38, -.115], [s * .07, 1.22, -.125], [s * .11, 1.08, -.07], [s * .13, 1.03, .10]], .0125, { seg: 24, rad: 5 }), pt: 7, c: 0x9a9a9a, b: ix('chest') }))],
  tote: () => [{ g: rbox(.09, .30, .34, .03, 2), m: mtx(.215, .90, .03), pt: 7, b: ix('hips') }, { g: tube([[.215, 1.04, -.09], [.20, 1.25, -.06], [.105, 1.47, -.025], [.17, 1.30, .06], [.215, 1.04, .13]], .009, { seg: 22, rad: 5 }), pt: 7, c: 0xa8a8a8, b: ix('chest') }],
  book: hm => [{ g: rbox(.115, .165, .014, .003, 1), m: hm.R.clone().multiply(mtx(.02, -.095, .034, 0, 0, .1)), pt: 7, b: ix('handR') }, { g: rbox(.108, .158, .010, .002, 1), m: hm.R.clone().multiply(mtx(.02, -.095, .0405, 0, 0, .1)), pt: 5, c: 0xf2ecdd, b: ix('handR') }],
};
// ── 姿勢
const F0 = (s, x, y, z, q, p) => ({ t: [s * x, y, z], pole: p || [s * .10, .0, 1], q: q || Q(0, s * .10, 0) }), A0 = (s, x, y, z, p, q) => ({ t: [s * x, y, z], pole: p || [s * .25, -.2, -1], q });
const RG = frame({}), up = (s, d, n) => handQ(RG, s, d, n);
export const POSE = {
  down: r => ({ hl: A0(1, .222, .865, .03), hr: A0(-1, .222, .865, .035) }),
  clasp: r => ({ hl: A0(1, .062, .905, .175, [.55, -.5, -.7]), hr: A0(-1, .055, .885, .185, [-.55, -.5, -.7]) }),
  phone: r => ({ hr: A0(-1, .055, 1.165 + r * .07, .245, [-.55, -1, -.25], up(-1, [.22, .78, .30], [.12, .34, -1])), hl: r > .5 ? A0(1, .205, .885, .05) : A0(1, .035, 1.05, .215, [.7, -.6, -.5]), neck: [.16, 0, 0], head: [.24, 0, 0] }),
  book: r => ({ hr: A0(-1, .06, 1.15, .27, [-.6, -1, -.2], up(-1, [.18, .82, .25], [.1, .3, -1])), hl: A0(1, .10, 1.13, .26, [.6, -1, -.2]), neck: [.16, 0, 0], head: [.26, 0, 0] }),
  fold: r => ({ hl: A0(1, -.07, 1.17, .175, [.75, -.55, -.1], up(1, [-1, .12, -.1], [0, -.1, -1])), hr: A0(-1, -.075, 1.13, .215, [-.75, -.55, -.1], up(-1, [1, .12, -.1], [0, -.1, -1])) }),
  sack: r => ({ hl: A0(1, .11, 1.03, .235, [.6, -.7, -.5]), hr: A0(-1, .11, 1.05, .235, [-.6, -.7, -.5]) }),
};
export const SIT = { p: [0, .535, .0], hips: [-.10, 0, 0], spine: [.06, 0, 0], chest: [.06, 0, 0], neck: [.04, 0, 0], head: [0, 0, 0], fl: F0(1, .105, .085, .40), fr: F0(-1, .105, .085, .41) };
const sit = { lap: { hl: A0(1, .075, .66, .235, [.6, -.3, -.5]), hr: A0(-1, .07, .655, .245, [-.6, -.3, -.5]) }, phone: { hr: A0(-1, .05, .86, .275, [-.6, -1, -.2], up(-1, [.2, .75, .35], [.1, .4, -1])), hl: A0(1, .07, .68, .23, [.6, -.3, -.5]), neck: [.22, 0, 0], head: [.28, 0, 0] }, book: { hr: A0(-1, .07, .82, .29, [-.6, -1, -.2], up(-1, [.2, .8, .3], [.1, .35, -1])), hl: A0(1, .09, .80, .28, [.6, -1, -.2]), neck: [.22, 0, 0], head: [.30, 0, 0] }, nap: { hl: A0(1, .07, .655, .225, [.6, -.3, -.5]), hr: A0(-1, .06, .65, .235, [-.6, -.3, -.5]), neck: [.30, 0, .10], head: [.38, 0, .14] } };
export const stand = (kind, r, w = .105) => ({ p: [0, w > .15 ? .925 : .952, 0], hips: [0, 0, 0], spine: [.01, 0, 0], chest: [.02, 0, 0], neck: [.02, 0, 0], head: [.02, 0, 0], fl: F0(1, w, .085, .005 + (r - .5) * .05), fr: F0(-1, w, .085, -.005 - (r - .5) * .05), ...POSE[kind](r) });
export const seated = kind => ({ ...SIT, ...sit[kind] });
export const walk = (ph, m = 1) => { const a = ph * TAU, f = (s, o) => { const c = Math.cos(a + o), u = Math.max(0, Math.sin(a + o)); return F0(s, .10, .085 + u * .12 * m, .27 * c * m + .02, Q((u * .35 - Math.max(0, -c) * .25) * m, 0, 0)); }; return { p: [0, .955 - .024 * m - .018 * Math.cos(a * 2) * m, 0], hips: [.05 * m, .10 * Math.cos(a) * m, 0], spine: [.04 * m, 0, 0], chest: [.03 * m, -.12 * Math.cos(a) * m, 0], neck: [0, 0, 0], head: [-.03, 0, 0], hl: A0(1, .235, .87, .04 - .20 * Math.cos(a) * m), hr: A0(-1, .235, .87, .04 + .20 * Math.cos(a) * m), fl: f(1, 0), fr: f(-1, PI) }; };
export { F0, A0, up };
// ── 材質：骨の表を読んで体を動かし、服のもようと色をつける
const VERT = `uniform highp sampler2D bT;attribute vec4 si,sw;attribute float pt,iR;attribute vec3 tint;attribute vec4 c0,c1,ht,ln;varying vec3 vRp,vCc;varying float vPt;varying vec2 vSt;varying vec4 vHt;
vec3 hx(float v){return vec3(floor(v/65536.),mod(floor(v/256.),256.),mod(v,256.))/255.;}vec3 tl(vec3 c){return mix(c/12.92,pow((c+.055)/1.055,vec3(2.4)),step(.04045,c));}
void bone(inout vec3 p,inout vec3 n){int y=int(iR+.5);vec4 a=vec4(0.),b=a,c=a;for(int i=0;i<4;i++){float w=sw[i];if(w<.002)continue;int x=int(si[i]+.5)*3;a+=w*texelFetch(bT,ivec2(x,y),0);b+=w*texelFetch(bT,ivec2(x+1,y),0);c+=w*texelFetch(bT,ivec2(x+2,y),0);}vec4 q=vec4(p,1.);p=vec3(dot(a,q),dot(b,q),dot(c,q));n=normalize(vec3(dot(a.xyz,n),dot(b.xyz,n),dot(c.xyz,n)));float k=clamp(p.y/1.65,0.,1.15);p.xz+=ln.zw*pow(1.-min(k,1.),1.5)+ln.xy*pow(k,1.5);}
`;
const NOISE = 'float hq(vec3 p){p=fract(p*.3183+.1);p*=17.;return fract(p.x*p.y*p.z*(p.x+p.y+p.z));}float nq(vec3 x){vec3 i=floor(x),f=fract(x);f=f*f*(3.-2.*f);return mix(mix(mix(hq(i),hq(i+vec3(1,0,0)),f.x),mix(hq(i+vec3(0,1,0)),hq(i+vec3(1,1,0)),f.x),f.y),mix(mix(hq(i+vec3(0,0,1)),hq(i+vec3(1,0,1)),f.x),mix(hq(i+vec3(0,1,1)),hq(i+vec3(1,1,1)),f.x),f.y),f.z);}';
// 服の種類（vSt.x）：0 ニット 1 スーツ 2 ジャンパー 3 しまシャツ 4 えりつきシャツ 5 ダウン 6 カーディガン
const WEARS = `
float ax=abs(vRp.x),yy=vRp.y,zz=vRp.z,st=vSt.x,bump=0.;bool fr=zz>.0&&ax<.19&&yy<1.52,tr=ax<.215;
#define LN(d,w) smoothstep(w+pxw,w,abs(d))
float pxw=fwidth(vRp.y)*.8+fwidth(vRp.x)*.8+.0004;
if(vPt>.5&&vPt<1.5){vec3 c=col;float nn=nq(vRp*620.);
if(st<.5){c*=.93+.09*sin(yy*620.+sin(vRp.x*300.)*.5)*clamp(1.-pxw*240.,0.,1.);c*=mix(1.,.86,LN(yy-.905,.03)*step(ax,.25));rg=.92;}
else if(st<1.5){float v=max(0.,yy-1.15)*.36;if(fr&&zz>.02){float in1=smoothstep(v+pxw,v,ax)*step(1.15,yy);float lp=LN(ax-v-.028-.03*smoothstep(1.2,1.4,yy),.0025)*step(1.17,yy);c*=1.-.45*lp-.35*LN(vRp.x-.004,.002)*step(yy,1.15);c*=1.-.6*max(smoothstep(.0085+pxw,.0085,length(vec2(vRp.x+.012,yy-1.12))),smoothstep(.0085+pxw,.0085,length(vec2(vRp.x+.012,yy-1.01))));c*=1.-.4*LN(yy-1.0-.0*ax,.0022)*step(.06,ax)*step(ax,.14);vec3 sh=vec3(.80,.83,.88)*(.95+.05*step(.5,fract(vRp.x*70.)));float tw=.013+.045*max(0.,1.40-yy)*.35+.009*step(1.425,yy);vec3 ti=tl2(hx2(c1v))*(.8+.35*step(.5,fract((yy+vRp.x)*26.)));sh=mix(sh,ti,smoothstep(tw+pxw,tw,ax)*step(yy,1.455));c=mix(c,sh,in1);}c*=.95+.08*nn;rg=.78;}
else if(st<2.5){c*=1.-.35*LN(vRp.x,.0065)*step(0.,zz)*step(ax,.02);c=mix(c,vec3(.62,.63,.65),LN(vRp.x,.0022)*step(0.,zz)*step(ax,.02));c*=1.-.3*(LN(ax-.105-.25*(yy-1.02),.0022)*step(.94,yy)*step(yy,1.08)*step(0.,zz));c*=1.-.28*LN(yy-1.36,.002)*step(ax,.24);c*=mix(1.,.8,step(yy,.915)*step(ax,.26));c*=.94+.1*nn;rg=.62;}
else if(st<3.5){float s=smoothstep(.40-pxw*20.,.40+pxw*20.,abs(fract(yy*23.)-.5)*2.)*clamp(1.4-pxw*30.,.55,1.);c=mix(c,vec3(.80,.81,.80),1.-s);c*=.95+.08*nn;}
else if(st<4.5){c*=1.-.18*LN(vRp.x-.014,.0015)*step(0.,zz)-.12*LN(vRp.x+.014,.0015)*step(0.,zz);float by=abs(fract(yy*10.5)-.5)/10.5;c=mix(c,vec3(.9),smoothstep(.0055+pxw,.0055,length(vec2(vRp.x,by)))*step(0.,zz)*step(yy,1.43)*.8);c*=1.-.2*LN(length(vec2(ax-.075,(yy-1.29)*1.0))-.035,.0015)*step(0.,zz);c*=.95+.08*nn;rg=.8;}
else if(st<5.5){float q=abs(fract(yy*13.+.12*sin(vRp.x*14.))-.5)*2.;c*=.72+.34*pow(q,.45);bump=1.;c*=1.-.4*LN(vRp.x,.005)*step(0.,zz)*step(ax,.02);rg=.42;}
else{float v=max(0.,yy-1.19)*.30;if(fr&&zz>.02){float in1=smoothstep(v+pxw,v,ax)*step(1.19,yy);c*=1.-.2*LN(ax-v-.008,.009)*step(1.19,yy)-.25*LN(vRp.x-.012,.0025)*step(yy,1.19);c=mix(c,vec3(.88,.86,.82),in1);}c*=.93+.09*sin(vRp.x*480.)*clamp(1.-pxw*200.,0.,1.);rg=.9;}
col=c;}
else if(vPt>1.5&&vPt<2.5){float jn=vSt.y;col*=.93+.10*nq(vRp*(jn>.5?900.:500.));if(jn>.5){col*=1.+.22*smoothstep(.12,.0,abs(ax-.10))*step(0.,zz)*smoothstep(.4,.7,yy);col*=1.-.3*LN(ax-.155,.0018)*step(abs(zz),.05);}else col*=1.+.10*smoothstep(.006,.0,abs(ax-.108))*step(0.,zz);rg=jn>.5?.9:.8;}
`;
export function folkMat(bT, lite) {
  const inj = (s, col) => { s.uniforms.bT = bT; const P = 'vec3 objectNormal=normal,pp=position;bone(pp,objectNormal);'; s.vertexShader = VERT + (col ? s.vertexShader.replace('#include <beginnormal_vertex>', P) : s.vertexShader.replace('#include <beginnormal_vertex>', '')).replace('#include <begin_vertex>', (col ? '' : P) + 'vec3 transformed=pp;' + (col ? 'vRp=position;vPt=pt;vHt=ht;vSt=vec2(mod(c1.z,16.),floor(c1.z/16.));vC1=c1.w;vCc=tl(hx(pt<.5?c0.x:pt<1.5?c0.y:pt<2.5?c0.z:pt<3.5?c1.x:pt<4.5?c0.w:pt<5.5?16777215.:pt<6.5?16777215.:c1.y))*tint;' : '')); if (col) s.vertexShader = 'flat varying float vC1;\n' + s.vertexShader; };
  const m = onMat(new THREE.MeshPhysicalMaterial({ roughness: .8, envMapIntensity: .9, sheen: lite ? 0 : .35, sheenRoughness: .5, sheenColor: 0x99a0a8 }), 'folk' + lite, s => {
    inj(s, true); s.fragmentShader = `flat varying float vC1;varying vec3 vRp,vCc;varying float vPt;varying vec2 vSt;varying vec4 vHt;\n${NOISE}vec3 hx2(float v){return vec3(floor(v/65536.),mod(floor(v/256.),256.),mod(v,256.))/255.;}vec3 tl2(vec3 c){return mix(c/12.92,pow((c+.055)/1.055,vec3(2.4)),step(.04045,c));}float fo(vec3 p){vec3 q=vec3(abs(p.x),p.yz);float a=nq(vec3(q.x*16.+q.y*9.,q.y*6.-q.x*7.,q.z*12.)),b=nq(vec3(q.x*30.-q.y*14.,q.y*12.+q.x*12.,q.z*22.)+5.);return smoothstep(.15,.9,a)*.68+b*.32;}\n`
      + s.fragmentShader.replace('#include <map_fragment>', `vec3 col=vCc;float rg=.8,c1v=vC1;bool cloth=vPt>.5&&vPt<2.5;${WEARS}
if(vPt<.5){rg=.5;col*=mix(vec3(.93,.87,.85),vec3(1.05,1.03,1.02),nq(vRp*46.));}else if(vPt>2.5&&vPt<3.5){rg=.42;col=mix(col,col*.35+.02,smoothstep(.022,.018,vRp.y));}else if(vPt>3.5&&vPt<4.5){float h=nq(vec3(vRp.x*260.,vRp.y*14.,vRp.z*260.));col*=.62+.75*h;rg=.42+.2*h;}else if(vPt>4.5&&vPt<5.5)rg=.16;else if(vPt>6.5)rg=.6;
float fF=0.;if(cloth){fF=fo(vRp);col*=.89+.15*fF;float k=vHt.w*(vPt<1.5?1.:.30),k2=k*smoothstep(.04,.5,k);col=mix(col,vHt.rgb*(.72+.36*fF),k2);}diffuseColor.rgb=col;`).replace('#include <roughnessmap_fragment>', 'float roughnessFactor=rg;')
        .replace('#include <normal_fragment_maps>', lite ? '' : `if(cloth){float e=.005;vec3 g=vec3(fF-fo(vRp+vec3(e,0,0)),fF-fo(vRp+vec3(0,e,0)),fF-fo(vRp+vec3(0,0,e)));if(bump>.5&&vPt<1.5)g.y+=.16*sin(vRp.y*81.68+1.5*sin(vRp.x*14.));normal=normalize(normal+mat3(viewMatrix)*g*1.7);}`)
        .replace('#include <emissivemap_fragment>', `float fz=pow(1.-saturate(dot(normal,normalize(vViewPosition))),3.);if(vPt<.5)totalEmissiveRadiance+=vCc*vec3(.16,.05,.03)*(fz+.18);else totalEmissiveRadiance+=col*fz*.10;if(cloth)totalEmissiveRadiance+=vHt.rgb*vHt.w*(vPt<1.5?1.:.4)*(.07+.55*fz);if(vPt>4.5&&vPt<5.5&&vCc.b>.7&&vCc.r<.5)totalEmissiveRadiance+=vCc*.9;`);
  });
  const d = onMat(new THREE.MeshDepthMaterial({ depthPacking: THREE.RGBADepthPacking }), 'folkd', s => inj(s, false)); return [m, d];
}
// ── まとめ役
export const VAR = [
  { sex: 'm', build: .5, wear: [{ part: 'jacket' }, { part: 'pants' }], st: [1, 1, 2, 5] }, { sex: 'm', build: .85, wear: [{ part: 'long' }, { part: 'pants' }], st: [0, 0, 4, 4, 3] },
  { sex: 'f', build: .3, wear: [{ part: 'long', drape: .7 }, { part: 'pants' }], st: [0, 0, 4, 6, 6, 3] }, { sex: 'f', build: .35, wear: [{ part: 'jacket' }, { part: 'pants' }], st: [1, 2, 5, 6] }];
export const HEADS = [{ sex: 'm', style: 'short' }, { sex: 'm', style: 'none' }, { sex: 'f', style: 'long' }, { sex: 'f', style: 'bob' }, { sex: 'f', style: 'pony' }, { sex: 'f', style: 'bun' }];
const SK = [0xf1c9a5, 0xeebf97, 0xe8b58c, 0xf4d2b2, 0xdca47c, 0xc98f66], HR = [0x17120f, 0x1d1613, 0x2b1d16, 0x241a16, 0x3f2a1c, 0x5a3b24], TOPS = [0x3a4760, 0x7a828a, 0x54606c, 0x4a625c, 0xb2b6b8, 0x424652, 0x526c88, 0x5c7a80, 0x5d7f98, 0x5b5578, 0xd2d6d8, 0x2c3038, 0x6f8a86], SUIT = [0x2a3040, 0x33363d, 0x3e4654, 0x24282f, 0x4b4f57, 0x3b3a44], PANT = [0x2a2f3a, 0x3a3f49, 0x24262c, 0x4b5160, 0x5a5148, 0x33302e], JEAN = [0x35506f, 0x2b3f5a, 0x4a6684], TIE = [0x7c2230, 0x1f3f78, 0x2f5a4a, 0x6a4a80, 0x8a6a24];
const pk = (a, r) => a[Math.min(a.length - 1, r * a.length | 0)];
// 見た目を1人ぶん決める（s=乱数のもと）
export function look(s, o = {}) {
  const r = rng(s * 7 + 13); for (let i = 0; i < 3; i++) r(); const v = o.v ?? (r() * 4 | 0), f = v > 1, st = pk(VAR[v].st, r()), old = r() < .10, hd = f ? 2 + (r() * 4 | 0) : r() < .07 ? 1 : 0, jean = st !== 1 && r() < .45 ? 1 : 0, g = r();
  const L = { v, hd, st, jean, skin: pk(SK, r()), hair: old ? pk([0x8f8d8a, 0x6e6b68, 0xb5b2ae], r()) : pk(HR, r()), top: st === 1 ? pk(SUIT, r()) : pk(TOPS, r()), pants: jean ? pk(JEAN, r()) : pk(PANT, r()), shoe: st === 1 ? pk([0x1c1614, 0x2a1c14, 0x15161a], r()) : pk([0xe8e6e0, 0x2a2c31, 0x6b4a34, 0x9aa0a6], r()), tie: pk(TIE, r()), acc: pk([0x20242b, 0x2f4a6b, 0x6b3a2c, 0x4a5a3c, 0x7a6a50, 0x5a2f4a], r()), r: r(), r2: r(), r3: r(), glass: r() < .22, mask: r() < .24, cap: !f && st !== 1 && r() < .12, ...o };
  L.pose = o.pose || (g < .30 ? 'phone' : g < .52 ? 'down' : g < .72 ? 'clasp' : g < .80 ? 'fold' : g < .86 ? 'book' : g < .93 ? 'sack' : 'down'); return L;
}
export class Folk {
  // rows=姿勢の表の行数（人の数） max=1種類あたり何人まで出すか lod:{res, head} の細かさを、近く用・遠く用で2つ
  constructor(c, { rows = 140, max = 130, res = .026, lores = .04, parent, lite = 0 } = {}) {
    this.c = c; this.G = new THREE.Group(); (parent || c.scene).add(this.G); this.rows = rows; this.D = new Float32Array(NB * 3 * rows * 4); this.tx = new THREE.DataTexture(this.D, NB * 3, rows, THREE.RGBAFormat, THREE.FloatType); this.tx.needsUpdate = true; this.bT = { value: this.tx }; this.free = Array.from({ length: rows }, (_, i) => rows - 1 - i); this.max = max; this.res = [res, lores]; [this.mat, this.dep] = folkMat(this.bT, lite); this.S = {}; this.rig = {};
  }
  async build(step = async () => { }, { lods = [0, 1], vars = [0, 1, 2, 3], heads = [0, 1, 2, 3, 4, 5], gear = Object.keys(GEAR), n = {} } = {}) {
    for (const v of vars) { for (const k of lods) this.add('b' + v + k, bodyGeo(VAR[v], this.res[k]), n.b); this.mkRig(v); await step(); }
    for (const h of heads) { for (const k of lods) this.add('h' + h + k, headG(HEADS[h], k), n.h); await step(); }
    for (const g of gear) this.add('g' + g, pack(GEAR[g](VAR[vars[0]].hm)), n.g ?? 50); await step(); return this;
  }
  // 骨組みだけの人（姿勢の計算用）
  mkRig(v) { const h = new THREE.Group(); h.add(new THREE.Mesh(new THREE.BufferGeometry(), this.mat)); const f = { skin: { geometry: new THREE.BufferGeometry() }, wear: [], hands: [0, 1].map(() => ({ userData: { pure: h } })), skinMat: null }; const F = this.rig[v] = person({ h: 1.75, sex: VAR[v].sex, build: VAR[v].build, wear: [], shoe: null, face: false, like: f, skinMat: this.mat }); F.J = BN.map(n => F.R.J[n]); }
  add(k, g, max = this.max) { const A = {}; for (const [n, s] of [['iR', 1], ['c0', 4], ['c1', 4], ['ht', 4], ['ln', 4]]) { const a = A[n] = new THREE.InstancedBufferAttribute(new Float32Array(max * s), s); a.setUsage(THREE.DynamicDrawUsage); g.setAttribute(n, a); } const o = new THREE.InstancedMesh(g, this.mat, max); o.customDepthMaterial = this.dep; o.castShadow = o.receiveShadow = true; o.frustumCulled = false; o.count = 0; o.instanceMatrix.setUsage(THREE.DynamicDrawUsage); this.G.add(o); this.S[k] = { o, A, n: 0, max }; }
  // 1人ふやす：w={look}
  make(look) { const w = { L: look, row: this.free.pop() ?? 0, H: [0, 0, 0, 0], C0: [look.skin, look.top, look.pants, look.hair], C1: [look.shoe, look.acc, look.st + look.jean * 16, look.tie] }; return w; }
  drop(w) { if (w.row != null) this.free.push(w.row); w.row = null; }
  pose(w, P) { const F = this.rig[w.L.v] || this.rig[0]; F.pose(P); F.rig.updateMatrixWorld(true); const D = this.D; let k = w.row * NB * 12; for (let i = 0; i < NB; i++) { const e = F.B[BN[i]].matrixWorld.elements, [x, y, z] = F.J[i]; for (let r = 0; r < 3; r++) { const a = e[r], b = e[4 + r], c = e[8 + r]; D[k++] = a; D[k++] = b; D[k++] = c; D[k++] = e[12 + r] - a * x - b * y - c * z; } } this.dirty = 1; }
  begin() { for (const k in this.S) this.S[k].n = 0; this.tot = 0; }
  // 置く：x,y,z=足もと ry=向き s=[横,縦,奥] ln=[頭のずれx,z, 足のずれx,z]（世界の向き） H=力の色[r,g,b,強さ]
  put(w, x, y, z, ry, s, ln, lod = 0, H = w.H, noHead = 0) {
    const C = Math.cos(ry), Sn = Math.sin(ry), M = this._m ||= new THREE.Matrix4(), e = M.elements; e[0] = C * s[0]; e[1] = 0; e[2] = -Sn * s[0]; e[3] = 0; e[4] = 0; e[5] = s[1]; e[6] = 0; e[7] = 0; e[8] = Sn * s[2]; e[9] = 0; e[10] = C * s[2]; e[11] = 0; e[12] = x; e[13] = y; e[14] = z; e[15] = 1; const l0 = (ln[0] * C - ln[1] * Sn) / s[0], l1 = (ln[0] * Sn + ln[1] * C) / s[2], l2 = (ln[2] * C - ln[3] * Sn) / s[0], l3 = (ln[2] * Sn + ln[3] * C) / s[2], L = w.L; this.tot++;
    const one = k => { const q = this.S[k] || this.S[k.slice(0, -1) + '0'] || this.S[k.slice(0, -1) + '1']; if (!q || q.n >= q.max) return; const i = q.n++, A = q.A; q.o.setMatrixAt(i, M); A.iR.array[i] = w.row; A.c0.setXYZW(i, ...w.C0); A.c1.setXYZW(i, ...w.C1); A.ht.setXYZW(i, H[0], H[1], H[2], H[3]); A.ln.setXYZW(i, l0, l1, l2, l3); };
    one('b' + L.v + lod); if (noHead) return; one('h' + L.hd + lod); if (L.glass) one('gglass'); if (L.mask) one('gmask'); if (L.cap) one('gcap'); if (w.gear) one('g' + w.gear);
  }
  end() { for (const k in this.S) { const q = this.S[k]; q.o.count = q.n; if (!q.n) continue; q.o.instanceMatrix.needsUpdate = true; for (const a in q.A) q.A[a].needsUpdate = true; } if (this.dirty) { this.tx.needsUpdate = true; this.dirty = 0; } }
}
