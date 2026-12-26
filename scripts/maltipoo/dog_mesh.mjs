// マルプーと暮らす：3Dの犬の形を作る（なめらかな距離の式 → 面 → 骨の重みつき）。 node dog_mesh.mjs
// 単位はメートル、前が＋z、上が＋y。出力 sims/maltipoo-kurasu/img/dog.bin
import fs from 'node:fs'; import path from 'node:path'; import { fileURLToPath } from 'node:url';
const OUT = path.join(path.dirname(fileURLToPath(import.meta.url)), '../../sims/maltipoo-kurasu/img/dog.bin');
const B = { pel: 0, che: 1, neck: 2, head: 3, jaw: 4, earL: 5, earR: 6, t1: 7, t2: 8, fl1: 9, fl2: 10, fr1: 11, fr2: 12, hl1: 13, hl2: 14, hr1: 15, hr2: 16 };
const clamp = (x, a, b) => x < a ? a : x > b ? b : x, len = Math.hypot;
const smin = (a, b, k) => { const h = Math.max(k - Math.abs(a - b), 0) / k; return Math.min(a, b) - h * h * h * k / 6; };
const ell = (c, r) => p => { const x = (p[0] - c[0]) / r[0], y = (p[1] - c[1]) / r[1], z = (p[2] - c[2]) / r[2], k0 = len(x, y, z), k1 = len(x / r[0], y / r[1], z / r[2]); return k1 < 1e-9 ? -Math.min(...r) : k0 * (k0 - 1) / k1; };
const cap = (a, b, r0, r1) => p => { const d = [b[0] - a[0], b[1] - a[1], b[2] - a[2]], q = [p[0] - a[0], p[1] - a[1], p[2] - a[2]], t = clamp((q[0] * d[0] + q[1] * d[1] + q[2] * d[2]) / (d[0] ** 2 + d[1] ** 2 + d[2] ** 2), 0, 1); return len(q[0] - d[0] * t, q[1] - d[1] * t, q[2] - d[2] * t) - (r0 + (r1 - r0) * t); };
const h3 = (x, y, z) => { let n = Math.imul(x, 374761393) + Math.imul(y, 668265263) + Math.imul(z, 1274126177) | 0; n = Math.imul(n ^ n >>> 13, 1274126177); return ((n ^ n >>> 16) >>> 0) / 4294967296; };
// 巻き毛のふくらみ（近い点までの距離）
const curl = (p, f) => { const x = p[0] * f, y = p[1] * f, z = p[2] * f, X = Math.floor(x), Y = Math.floor(y), Z = Math.floor(z); let m = 9; for (let i = -1; i < 2; i++) for (let j = -1; j < 2; j++) for (let k = -1; k < 2; k++) { const a = X + i, b = Y + j, c = Z + k, d = len(a + .15 + .7 * h3(a, b, c) - x, b + .15 + .7 * h3(a + 17, b, c) - y, c + .15 + .7 * h3(a, b + 31, c) - z); if (d < m) m = d; } return 1 - Math.min(1, m / .95); };

// 部品：[骨, 式, 毛の長さ, 色の濃さ(-1うすい〜1こい), つなぎのなめらかさ, ふくらみ]
const S = s => [[s * .001, 0]], main = [
  [B.pel, ell([0, .196, -.092], [.073, .071, .078]), .017, 0, .05, 1], [B.che, ell([0, .203, .050], [.074, .078, .082]), .018, 0, .05, 1], [B.pel, cap([0, .197, -.07], [0, .2, .0], .068, .070), .017, 0, .05, 1], [B.che, cap([0, .2, .0], [0, .203, .05], .070, .072), .017, 0, .05, 1],
  [B.neck, cap([0, .225, .075], [0, .295, .108], .062, .064), .018, 0, .05, 1], [B.che, ell([0, .205, .112], [.052, .054, .036]), .020, -.25, .04, 1],
  [B.head, ell([0, .352, .128], [.093, .083, .085]), .017, 0, .035, 1], [B.head, ell([0, .405, .118], [.070, .050, .064]), .023, .05, .035, 1.2],
  [B.head, ell([.050, .322, .158], [.044, .041, .044]), .013, -.2, .03, .8], [B.head, ell([-.050, .322, .158], [.044, .041, .044]), .013, -.2, .03, .8],
  [B.head, ell([0, .323, .203], [.036, .027, .037]), .0062, -.55, .022, .35], [B.head, ell([.017, .314, .215], [.021, .019, .021]), .0066, -.6, .014, .3], [B.head, ell([-.017, .314, .215], [.021, .019, .021]), .0066, -.6, .014, .3],
  [B.head, ell([0, .352, .190], [.026, .022, .022]), .0065, -.35, .02, .3],
  [B.t1, cap([0, .228, -.150], [0, .275, -.183], .022, .026), .018, 0, .03, .8], [B.t2, ell([0, .318, -.188], [.038, .046, .038]), .026, -.1, .03, 1.3],
]; for (const [s, a, b, c, d] of [[1, B.fl1, B.fl2, B.hl1, B.hl2], [-1, B.fr1, B.fr2, B.hr1, B.hr2]]) main.push(
  [a, cap([s * .046, .175, .068], [s * .047, .108, .062], .037, .031), .014, 0, .03, .8], [b, cap([s * .047, .108, .062], [s * .047, .040, .070], .030, .029), .014, -.05, .025, .9], [b, ell([s * .047, .025, .080], [.030, .024, .036]), .010, -.15, .02, .6],
  [c, cap([s * .047, .180, -.095], [s * .052, .115, -.078], .052, .040), .015, 0, .035, .9], [d, cap([s * .052, .115, -.078], [s * .050, .055, -.112], .034, .028), .014, 0, .025, .8], [d, cap([s * .050, .055, -.112], [s * .050, .030, -.100], .028, .029), .013, -.05, .02, .9], [d, ell([s * .050, .025, -.090], [.030, .024, .035]), .010, -.15, .02, .6]);
const ear = s => [[s > 0 ? B.earL : B.earR, cap([s * .080, .392, .112], [s * .108, .330, .118], .021, .030), .020, .55, .03, 1.1], [s > 0 ? B.earL : B.earR, ell([s * .114, .292, .120], [.027, .043, .037]), .024, .75, .03, 1.3]];
const jaw = [[B.jaw, ell([0, .299, .196], [.026, .014, .030]), .0055, -.5, .012, .25], [B.jaw, ell([0, .300, .172], [.032, .016, .026]), .007, -.4, .012, .3]];
const EY = [[.039, .353, .199], [-.039, .353, .199]], NOSE = [0, .338, .238];

function field(parts, p) { let d = 1e9; for (const q of parts) d = d > 1e8 ? q[1](p) : smin(d, q[1](p), q[4]); return d; }
function mesh(parts, cell, lump) {
  let lo = [1e9, 1e9, 1e9], hi = [-1e9, -1e9, -1e9]; const f = p => { let d = field(parts, p); if (d < .03 && lump) { let w = 0, s = 0; for (const q of parts) { const k = Math.exp(-q[1](p) * 90); w += k; s += k * q[5]; } const e = Math.min(...EY.map(e => len(p[0] - e[0], p[1] - e[1], p[2] - e[2]))), g = clamp((e - .022) / .03, 0, 1); d -= (curl(p, 34) * .0095 + curl(p, 62) * .0035) * lump * s / w * g; } return d; };
  // だいたいの範囲
  for (let x = -.2; x < .2; x += .02) for (let y = -.04; y < .52; y += .02) for (let z = -.3; z < .34; z += .02) if (field(parts, [x, y, z]) < .03) { const p = [x, y, z]; for (let a = 0; a < 3; a++) { lo[a] = Math.min(lo[a], p[a] - .03); hi[a] = Math.max(hi[a], p[a] + .03); } }
  const n = [0, 1, 2].map(a => Math.ceil((hi[a] - lo[a]) / cell) + 1), V = new Float32Array(n[0] * n[1] * n[2]), id = (i, j, k) => i + n[0] * (j + n[1] * k); for (let k = 0; k < n[2]; k++) for (let j = 0; j < n[1]; j++) for (let i = 0; i < n[0]; i++) V[id(i, j, k)] = f([lo[0] + i * cell, lo[1] + j * cell, lo[2] + k * cell]);
  const P = [], I = [], at = new Map(); const E = [[0, 1], [0, 2], [0, 4], [1, 3], [1, 5], [2, 3], [2, 6], [3, 7], [4, 5], [4, 6], [5, 7], [6, 7]];
  for (let k = 0; k < n[2] - 1; k++) for (let j = 0; j < n[1] - 1; j++) for (let i = 0; i < n[0] - 1; i++) { const c = [...Array(8).keys()].map(b => V[id(i + (b & 1), j + (b >> 1 & 1), k + (b >> 2))]); let s = [0, 0, 0], m = 0; for (const [a, b] of E) if ((c[a] < 0) !== (c[b] < 0)) { const t = c[a] / (c[a] - c[b]); for (let q = 0; q < 3; q++) { const A = a >> q & 1, D = b >> q & 1; s[q] += A + (D - A) * t; } m++; } if (m) { at.set(id(i, j, k), P.length); P.push([lo[0] + (i + s[0] / m) * cell, lo[1] + (j + s[1] / m) * cell, lo[2] + (k + s[2] / m) * cell]); } }
  const Q = (a, b, c, d, fl) => { const v = [a, b, c, d].map(x => at.get(x)); if (v.some(x => x === undefined)) return; fl ? I.push(v[0], v[1], v[2], v[0], v[2], v[3]) : I.push(v[0], v[2], v[1], v[0], v[3], v[2]); };
  for (let k = 1; k < n[2] - 1; k++) for (let j = 1; j < n[1] - 1; j++) for (let i = 1; i < n[0] - 1; i++) { const a = V[id(i, j, k)] < 0; if (a !== V[id(i + 1, j, k)] < 0) Q(id(i, j - 1, k - 1), id(i, j, k - 1), id(i, j, k), id(i, j - 1, k), a); if (a !== V[id(i, j + 1, k)] < 0) Q(id(i - 1, j, k - 1), id(i - 1, j, k), id(i, j, k), id(i, j, k - 1), a); if (a !== V[id(i, j, k + 1)] < 0) Q(id(i - 1, j - 1, k), id(i, j - 1, k), id(i, j, k), id(i - 1, j, k), a); }
  for (const p of P) for (let t = 0; t < 2; t++) { const e = .0015, d = f(p), g = [0, 1, 2].map(a => { const q = [...p]; q[a] += e; const r = [...p]; r[a] -= e; return (f(q) - f(r)) / (2 * e); }), L = len(...g) || 1; for (let a = 0; a < 3; a++) p[a] -= g[a] / L * clamp(d / Math.max(.4, L), -cell, cell); }
  return { P, I, f };
}
const all = { p: [], n: [], w: [], b: [], a: [], i: [] };
function add(parts, cell, lump, root) {
  const { P, I, f } = mesh(parts, cell, lump), o = all.p.length / 3; for (const p of P) {
    const e = .004, g = [0, 1, 2].map(a => { const q = [...p]; q[a] += e; const r = [...p]; r[a] -= e; return f(q) - f(r); }), L = len(...g) || 1; all.p.push(...p); all.n.push(...g.map(v => v / L));
    const W = new Map(); let sw = 0, L1 = 0, T1 = 0; const dm = Math.min(...parts.map(q => q[1](p))); for (const q of parts) { const d = q[1](p) - dm, k = Math.exp(-d * 85), k2 = Math.exp(-d * 130); W.set(q[0], Math.max(W.get(q[0]) || 0, k)); sw += k2; L1 += k2 * q[2]; T1 += k2 * q[3]; } if (root !== undefined) { const t = clamp((p[1] - .335) / .055, 0, 1); W.set(root, t * 1.2); }
    let s = [...W].sort((a, b) => b[1] - a[1]).slice(0, 4), t = s.reduce((a, b) => a + b[1], 0); while (s.length < 4) s.push([0, 0]); all.b.push(...s.map(x => x[0])); all.w.push(...s.map(x => x[1] / t));
    let l = L1 / sw, dk = T1 / sw; const ed = Math.min(...EY.map(q => len(p[0] - q[0], p[1] - q[1], p[2] - q[2]))), nd = len(p[0] - NOSE[0], p[1] - NOSE[1], p[2] - NOSE[2]); l *= .12 + .88 * clamp((ed - .017) / .022, 0, 1); l *= .1 + .9 * clamp((nd - .012) / .016, 0, 1);
    // くぼみの暗さ（まわりの形にどれだけ囲まれているか）
    let oc = 0; const N = g.map(v => v / L); for (const h of [.012, .028, .055]) oc += Math.max(0, h - field(main, [p[0] + N[0] * h, p[1] + N[1] * h, p[2] + N[2] * h])) / h; all.a.push(l, dk, clamp(1 - oc * .3, .25, 1), clamp((.034 - ed) / .014, 0, 1)); }
  all.i.push(...I.map(v => v + o)); console.log('頂点', P.length, '三角形', I.length / 3);
}
add(main, +process.argv[2] || .0085, 1); add(ear(1), .0085, 1, B.head); add(ear(-1), .0085, 1, B.head); add(jaw, .0052, .5);
const nv = all.p.length / 3, ni = all.i.length; if (nv > 65535) throw new Error('頂点が多すぎる');
const buf = Buffer.alloc(8 + nv * (6 + 4 + 4 + 4 + 4) + ni * 2); buf.writeUInt32LE(nv, 0); buf.writeUInt32LE(ni, 4); let q = 8; for (const v of all.p) { buf.writeInt16LE(Math.round(v / .6 * 32767), q); q += 2; } for (let i = 0; i < nv; i++) { for (let k = 0; k < 3; k++) buf.writeInt8(Math.round(all.n[i * 3 + k] * 127), q++); q++; } for (const v of all.w) buf[q++] = Math.round(v * 255); for (const v of all.b) buf[q++] = v; for (let i = 0; i < nv; i++) { buf[q++] = Math.round(all.a[i * 4] / .03 * 255); buf[q++] = Math.round((all.a[i * 4 + 1] * .5 + .5) * 255); buf[q++] = Math.round(all.a[i * 4 + 2] * 255); buf[q++] = Math.round(all.a[i * 4 + 3] * 255); } for (const v of all.i) { buf.writeUInt16LE(v, q); q += 2; }
fs.writeFileSync(OUT, buf); console.log('書き出し', nv, ni / 3, (buf.length / 1024 | 0) + 'KB');
