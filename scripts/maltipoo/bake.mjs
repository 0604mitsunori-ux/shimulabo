// マルプーと暮らす：3D背景の「はね返りの光」を前もって計算する道具
//   node bake.mjs 場面 [場面…]          例) node bake.mjs living.day shop.day
//   node bake.mjs --all                   ぜんぶ
//   node bake.mjs --dir ../../sims/hatsukoi-school class --out E:/…   ほかのゲームの場面で答え合わせ
// 形は sims/maltipoo-kurasu/scenes.js の build() をそのまま使う。1頂点ごとに半球へ光線を飛ばし、
// 空の光・はね返り・照明を足しあわせて（直射日光は入れない）、bake/<場面>.bin に書く。
import { Worker, isMainThread, parentPort, workerData } from 'node:worker_threads';
import { fileURLToPath, pathToFileURL } from 'node:url';
import path from 'node:path';
import fs from 'node:fs';
import os from 'node:os';

const HERE = path.dirname(fileURLToPath(import.meta.url));
const args = process.argv.slice(2), opt = {}; const ids = [];
for (let i = 0; i < args.length; i++) { if (args[i].startsWith('--')) { const k = args[i].slice(2); if (['all', 'cmp'].includes(k)) opt[k] = 1; else opt[k] = args[++i]; } else ids.push(args[i]); }

// ---- 光線と三角形の当たり（BVH）
function buildBVH(P, I) {
  const n = I.length / 3, order = new Uint32Array(n), cx = new Float32Array(n * 3), bb = new Float32Array(n * 6);
  for (let i = 0; i < n; i++) { order[i] = i; for (let a = 0; a < 3; a++) { const x = P[I[i * 3] * 3 + a], y = P[I[i * 3 + 1] * 3 + a], z = P[I[i * 3 + 2] * 3 + a]; const lo = Math.min(x, y, z), hi = Math.max(x, y, z); bb[i * 6 + a] = lo; bb[i * 6 + 3 + a] = hi; cx[i * 3 + a] = (lo + hi) / 2; } }
  const nb = [], nd = []; // nb: 6つの境、nd: [left/start, count]
  const stack = [[0, n, -1]]; const BINS = 12;
  const bounds = (s, e) => { const b = [1e9, 1e9, 1e9, -1e9, -1e9, -1e9]; for (let i = s; i < e; i++) { const o = order[i] * 6; for (let a = 0; a < 3; a++) { if (bb[o + a] < b[a]) b[a] = bb[o + a]; if (bb[o + 3 + a] > b[3 + a]) b[3 + a] = bb[o + 3 + a]; } } return b; };
  const rec = (s, e) => {
    const id = nd.length / 2; const b = bounds(s, e); nb.push(...b); nd.push(0, 0); const c = e - s;
    if (c <= 4) { nd[id * 2] = s; nd[id * 2 + 1] = c; return id; }
    let best = 1e30, ba = -1, bs = 0; const cl = [1e9, 1e9, 1e9], ch = [-1e9, -1e9, -1e9]; for (let i = s; i < e; i++) for (let a = 0; a < 3; a++) { const v = cx[order[i] * 3 + a]; if (v < cl[a]) cl[a] = v; if (v > ch[a]) ch[a] = v; }
    for (let a = 0; a < 3; a++) { const L = ch[a] - cl[a]; if (L < 1e-6) continue; const cnt = new Array(BINS).fill(0), B = Array.from({ length: BINS }, () => [1e9, 1e9, 1e9, -1e9, -1e9, -1e9]);
      for (let i = s; i < e; i++) { const t = order[i], k = Math.min(BINS - 1, ((cx[t * 3 + a] - cl[a]) / L * BINS) | 0); cnt[k]++; const q = B[k]; for (let z = 0; z < 3; z++) { if (bb[t * 6 + z] < q[z]) q[z] = bb[t * 6 + z]; if (bb[t * 6 + 3 + z] > q[3 + z]) q[3 + z] = bb[t * 6 + 3 + z]; } }
      const ar = q => { const x = q[3] - q[0], y = q[4] - q[1], z = q[5] - q[2]; return x < 0 ? 0 : x * y + y * z + z * x; }, mg = (p, q) => { for (let z = 0; z < 3; z++) { p[z] = Math.min(p[z], q[z]); p[3 + z] = Math.max(p[3 + z], q[3 + z]); } };
      const R = []; let q = [1e9, 1e9, 1e9, -1e9, -1e9, -1e9], m = 0; for (let k = BINS - 1; k > 0; k--) { mg(q, B[k]); m += cnt[k]; R[k] = ar(q) * m; } q = [1e9, 1e9, 1e9, -1e9, -1e9, -1e9]; m = 0; for (let k = 0; k < BINS - 1; k++) { mg(q, B[k]); m += cnt[k]; const v = ar(q) * m + R[k + 1]; if (m && m < c && v < best) { best = v; ba = a; bs = cl[a] + L * (k + 1) / BINS; } } }
    let mid; if (ba < 0) mid = (s + e) >> 1; else { let i = s, j = e - 1; while (i <= j) { if (cx[order[i] * 3 + ba] < bs) i++; else { const t = order[i]; order[i] = order[j]; order[j] = t; j--; } } mid = i; if (mid <= s || mid >= e) mid = (s + e) >> 1; }
    rec(s, mid); const r = rec(mid, e); nd[id * 2] = r; nd[id * 2 + 1] = 0; return id;
  };
  void stack; rec(0, n); return { nb: Float32Array.from(nb), nd: Uint32Array.from(nd), order };
}
const sab = (T, a) => { const s = new SharedArrayBuffer(a.length * T.BYTES_PER_ELEMENT), v = new T(s); v.set(a); return v; };
const lin = v => Math.pow(v / 255, 2.2);

async function loadScene(dir, id) {
  const { SCENES } = await import(pathToFileURL(path.join(dir, 'scenes.js')).href), { Geo, MAT } = await import(pathToFileURL(path.join(dir, 'geo.js')).href);
  const [sid] = id.split('.'), def = SCENES[id] || SCENES[sid]; if (!def) throw new Error('場面がない: ' + id); const g = new Geo(); def.build(g, id); return { def, g, MAT };
}

if (isMainThread) {
  const dir = path.resolve(HERE, opt.dir || '../../sims/maltipoo-kurasu'); let list = ids; if (opt.all) list = Object.keys((await import(pathToFileURL(path.join(dir, 'scenes.js')).href)).SCENES);
  for (const id of list) await bake(dir, id);
} else worker();

async function bake(dir, id) {
  const T0 = Date.now(), { def, g, MAT } = await loadScene(dir, id), nv = g.p.length / 3, P = Float32Array.from(g.p), I = Uint32Array.from(g.i.filter((_, k) => g.m[g.i[k - k % 3]] !== MAT.lace)), nt = I.length / 3; // レースのカーテンは、光を通す
  const bv = buildBVH(P, I), col = new Float32Array(nv * 3), emi = new Float32Array(nv), kind = Uint8Array.from(g.m), gp = Uint8Array.from(g.gp && g.gp.length === nv ? g.gp : new Array(nv).fill(0));
  const K = { [MAT.plank]: .84, [MAT.gym]: .84, [MAT.wood]: .92, [MAT.asphalt]: .97, [MAT.grass]: .9, [MAT.concrete]: .93, [MAT.books]: .28, [MAT.brick]: .85, [MAT.dirt]: .95 };
  for (let i = 0; i < nv; i++) { const k = K[g.m[i]] ?? 1; for (let a = 0; a < 3; a++) col[i * 3 + a] = Math.min(.86, lin(g.c[i * 3 + a]) * k); emi[i] = g.e[i]; }
  // となりの頂点（平らな面のならし用）と、少し内がわへずらした計算位置
  const sum = new Float32Array(nv * 3), cnt = new Uint16Array(nv); for (let t = 0; t < nt; t++) for (let a = 0; a < 3; a++) { const v = I[t * 3 + a]; for (let b = 1; b < 3; b++) { const w = I[t * 3 + (a + b) % 3]; for (let z = 0; z < 3; z++) sum[v * 3 + z] += P[w * 3 + z] - P[v * 3 + z]; cnt[v]++; } }
  const Q = new Float32Array(nv * 3); for (let i = 0; i < nv; i++) { const c = cnt[i] || 1, d = [sum[i * 3] / c, sum[i * 3 + 1] / c, sum[i * 3 + 2] / c], dn = d[0] * g.n[i * 3] + d[1] * g.n[i * 3 + 1] + d[2] * g.n[i * 3 + 2]; for (let z = 0; z < 3; z++) d[z] -= dn * g.n[i * 3 + z]; const L = Math.hypot(...d) || 1, s = Math.min(.025, L * .3) / L; for (let z = 0; z < 3; z++) Q[i * 3 + z] = P[i * 3 + z] + d[z] * s + g.n[i * 3 + z] * .006; }
  const sees = def.sees || null; // sees[持ち主の組] = 見える組のビット
  const S = { P: sab(Float32Array, P), I: sab(Uint32Array, I), N: sab(Float32Array, g.n), Q: sab(Float32Array, Q), C: sab(Float32Array, col), E: sab(Float32Array, emi), M: sab(Uint8Array, kind), G: sab(Uint8Array, gp), nb: sab(Float32Array, bv.nb), nd: sab(Uint32Array, bv.nd), od: sab(Uint32Array, bv.order), A: new Float32Array(new SharedArrayBuffer(nv * 12)), B: new Float32Array(new SharedArrayBuffer(nv * 12)) };
  const L = Math.hypot(...def.sun), sun = def.sun.map(v => v / L), cfg = { sun, sc: def.sc, amb: def.amb, lights: g.lights, sees, leaf: MAT.leaf, cloth: MAT.cloth, skyBlock: def.skyBlock || 0 };
  const nw = Math.max(2, os.cpus().length - 1), ws = Array.from({ length: nw }, () => new Worker(fileURLToPath(import.meta.url), { workerData: { S, cfg, nv } }));
  const run = (pass, spp) => new Promise((ok, ng) => { let next = 0, live = nw; const CH = 1500; for (const w of ws) { w.removeAllListeners('message'); w.removeAllListeners('error'); w.on('error', ng); const go = () => { if (next >= nv) { if (--live === 0) ok(); return; } const a = next; next += CH; w.postMessage({ a, b: Math.min(nv, a + CH), pass, spp }); }; w.on('message', go); go(); } });
  const SPP = +(opt.spp || 320), passes = +(opt.passes || 4);
  for (let p = 0; p < passes; p++) { await run(p, p === passes - 1 ? SPP : Math.max(48, SPP >> 2)); S.A.set(S.B); smooth(S, nt, nv, p === passes - 1 ? 2 : 2); }
  ws.forEach(w => w.terminate());
  // 書き出し：平方根をとって1バイトずつ、色ごとに差分
  const srt = Float32Array.from(S.A).sort(), bs = Math.max(.05, Math.min(srt[Math.floor(srt.length * .9985)] * 1.05, 6)), out = Buffer.alloc(8 + nv * 3); out.writeFloatLE(bs, 0); out.writeUInt32LE(nv, 4);
  for (let c = 0; c < 3; c++) { let a = 0; for (let i = 0; i < nv; i++) { const v = Math.round(Math.sqrt(Math.min(1, Math.max(0, S.A[i * 3 + c] / bs))) * 255); out[8 + c * nv + i] = (v - a) & 255; a = v; } }
  const mean = [0, 0, 0]; for (let i = 0; i < nv; i++) for (let c = 0; c < 3; c++) mean[c] += S.A[i * 3 + c] / nv;
  if (opt.cmp) { const raw = fs.readFileSync(path.join(dir, 'bake', id + '.bin')), b0 = raw.readFloatLE(0), m0 = [0, 0, 0]; let err = 0; for (let c = 0; c < 3; c++) { let a = 0; for (let i = 0; i < nv; i++) { a = (a + raw[8 + c * nv + i]) & 255; const v = (a / 255) ** 2 * b0; m0[c] += v / nv; err += Math.abs(v - S.A[i * 3 + c]) / nv / 3; } } console.log('  もとの平均', m0.map(v => v.toFixed(3)).join(' '), 'bs', b0.toFixed(2), ' 差の平均', err.toFixed(3)); }
  const od = opt.out || path.join(dir, 'bake'); fs.mkdirSync(od, { recursive: true }); if (!opt.cmp) fs.writeFileSync(path.join(od, id + '.bin'), out);
  console.log(`${id}: 頂点 ${nv} 三角形 ${nt} bs ${bs.toFixed(2)} 平均 ${mean.map(v => v.toFixed(3)).join(' ')} ${((Date.now() - T0) / 1000).toFixed(1)}秒`);
}
// 平らにつながった頂点どうしでならす（ざらつき消し）。辺の長さで重みをつけ、影のふちは残す
function smooth(S, nt, nv, times) { const { I, A, N, P } = S; for (let q = 0; q < times; q++) { const s = new Float32Array(nv * 3), w = new Float32Array(nv); for (let t = 0; t < nt; t++) for (let a = 0; a < 3; a++) { const i = I[t * 3 + a], j = I[t * 3 + (a + 1) % 3]; if (N[i * 3] * N[j * 3] + N[i * 3 + 1] * N[j * 3 + 1] + N[i * 3 + 2] * N[j * 3 + 2] < .8) continue; const li = A[i * 3] + A[i * 3 + 1] + A[i * 3 + 2], lj = A[j * 3] + A[j * 3 + 1] + A[j * 3 + 2], r = Math.abs(li - lj) / (li + lj + .02), k = Math.exp(-r * r * 40) / (1 + 3 * Math.hypot(P[i * 3] - P[j * 3], P[i * 3 + 1] - P[j * 3 + 1], P[i * 3 + 2] - P[j * 3 + 2])); for (let c = 0; c < 3; c++) { s[i * 3 + c] += A[j * 3 + c] * k; s[j * 3 + c] += A[i * 3 + c] * k; } w[i] += k; w[j] += k; } for (let i = 0; i < nv; i++) if (w[i] > 0) for (let c = 0; c < 3; c++) A[i * 3 + c] = (A[i * 3 + c] * 1.6 + s[i * 3 + c] / w[i]) / 2.6; } }

function worker() {
  const { S, cfg } = workerData, { P, I, N, Q, C, E, M, G, nb, nd, od, A, B } = S, { sun, sc, amb, lights, sees, leaf, cloth } = cfg, sunOn = sc[0] > 0; const st = new Int32Array(96); let hT = 0, hU = 0, hV = 0, hI = -1;
  const mask = sees ? sees : null;
  function trace(ox, oy, oz, dx, dy, dz, tmax, any, mk) {
    const ix = 1 / (dx || 1e-12), iy = 1 / (dy || 1e-12), iz = 1 / (dz || 1e-12); let sp = 0, best = tmax; hI = -1; st[sp++] = 0;
    while (sp) { const k = st[--sp], o = k * 6; let a = (nb[o] - ox) * ix, b = (nb[o + 3] - ox) * ix; let t0 = a < b ? a : b, t1 = a < b ? b : a; a = (nb[o + 1] - oy) * iy; b = (nb[o + 4] - oy) * iy; t0 = Math.max(t0, a < b ? a : b); t1 = Math.min(t1, a < b ? b : a); a = (nb[o + 2] - oz) * iz; b = (nb[o + 5] - oz) * iz; t0 = Math.max(t0, a < b ? a : b); t1 = Math.min(t1, a < b ? b : a); if (t1 < 0 || t0 > t1 * 1.0000004 + 1e-6 || t0 > best) continue;
      const c = nd[k * 2 + 1]; if (!c) { const l = k + 1, r = nd[k * 2]; if ((dx * (nb[r * 6] + nb[r * 6 + 3] - nb[l * 6] - nb[l * 6 + 3]) + dy * (nb[r * 6 + 1] + nb[r * 6 + 4] - nb[l * 6 + 1] - nb[l * 6 + 4]) + dz * (nb[r * 6 + 2] + nb[r * 6 + 5] - nb[l * 6 + 2] - nb[l * 6 + 5])) > 0) { st[sp++] = r; st[sp++] = l; } else { st[sp++] = l; st[sp++] = r; } continue; }
      const s = nd[k * 2]; for (let q = s; q < s + c; q++) { const t = od[q] * 3, i0 = I[t], i1 = I[t + 1], i2 = I[t + 2]; if (mk && !(mk >> G[i0] & 1)) continue; const ax = P[i0 * 3], ay = P[i0 * 3 + 1], az = P[i0 * 3 + 2], e1x = P[i1 * 3] - ax, e1y = P[i1 * 3 + 1] - ay, e1z = P[i1 * 3 + 2] - az, e2x = P[i2 * 3] - ax, e2y = P[i2 * 3 + 1] - ay, e2z = P[i2 * 3 + 2] - az; const px = dy * e2z - dz * e2y, py = dz * e2x - dx * e2z, pz = dx * e2y - dy * e2x, de = e1x * px + e1y * py + e1z * pz; if (de > -1e-12 && de < 1e-12) continue; const iv = 1 / de, sx = ox - ax, sy = oy - ay, sz = oz - az, u = (sx * px + sy * py + sz * pz) * iv; if (u < 0 || u > 1) continue; const qx = sy * e1z - sz * e1y, qy = sz * e1x - sx * e1z, qz = sx * e1y - sy * e1x, v = (dx * qx + dy * qy + dz * qz) * iv; if (v < 0 || u + v > 1) continue; const T = (e2x * qx + e2y * qy + e2z * qz) * iv; if (T > 1e-4 && T < best) { best = T; hU = u; hV = v; hI = t; hT = T; if (any) return true; } } }
    return hI >= 0; }
  let seed = 1; const rnd = () => { seed = (seed + 0x6D2B79F5) | 0; let t = Math.imul(seed ^ seed >>> 15, 1 | seed); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
  const z = amb.zen, h = amb.hor, gn = amb.gnd, k = amb.k;
  parentPort.on('message', ({ a, b, pass, spp }) => {
    for (let i = a; i < b; i++) { seed = (i * 2654435761 + pass * 97) | 0; const nx = N[i * 3], ny = N[i * 3 + 1], nz = N[i * 3 + 2], ox = Q[i * 3], oy = Q[i * 3 + 1], oz = Q[i * 3 + 2], mk = mask ? mask[G[i]] : 0;
      const s = nz >= 0 ? 1 : -1, aa = -1 / (s + nz), bb = nx * ny * aa, tx = 1 + s * nx * nx * aa, ty = s * bb, tz = -s * nx, bx = bb, by = s + ny * ny * aa, bz = -ny; const r1 = rnd(), r2 = rnd(); let R = 0, Gg = 0, Bb = 0;
      const two = M[i] === leaf || M[i] === cloth;
      for (let q = 0; q < spp; q++) { const u = (q * .7548776662466927 + r1) % 1, v = (q * .5698402909980532 + r2) % 1, r = Math.sqrt(u), f = v * 6.283185307, x = Math.cos(f) * r, y = Math.sin(f) * r, w = Math.sqrt(Math.max(0, 1 - u)); let dx = tx * x + bx * y + nx * w, dy = ty * x + by * y + ny * w, dz = tz * x + bz * y + nz * w, X = ox, Y = oy, Z = oz; if (two && (q & 3) === 0) { const c = 2 * w; dx -= nx * c; dy -= ny * c; dz -= nz * c; X -= nx * .008; Y -= ny * .008; Z -= nz * .008; }
        if (!trace(X, Y, Z, dx, dy, dz, 400, false, mk)) { if (dy < 0) { R += gn[0] * k; Gg += gn[1] * k; Bb += gn[2] * k; } else { const e = Math.pow(dy, .55); R += (h[0] + (z[0] - h[0]) * e) * k; Gg += (h[1] + (z[1] - h[1]) * e) * k; Bb += (h[2] + (z[2] - h[2]) * e) * k; } continue; }
        const t = hI, i0 = I[t], i1 = I[t + 1], i2 = I[t + 2], U = hU, V = hV, W = 1 - U - V, T = hT; let hnx = N[i0 * 3] * W + N[i1 * 3] * U + N[i2 * 3] * V, hny = N[i0 * 3 + 1] * W + N[i1 * 3 + 1] * U + N[i2 * 3 + 1] * V, hnz = N[i0 * 3 + 2] * W + N[i1 * 3 + 2] * U + N[i2 * 3 + 2] * V; const cr = C[i0 * 3] * W + C[i1 * 3] * U + C[i2 * 3] * V, cg = C[i0 * 3 + 1] * W + C[i1 * 3 + 1] * U + C[i2 * 3 + 1] * V, cb = C[i0 * 3 + 2] * W + C[i1 * 3 + 2] * U + C[i2 * 3 + 2] * V, em = E[i0];
        let lr = em, lg = em, lb = em; if (pass) { lr += A[i0 * 3] * W + A[i1 * 3] * U + A[i2 * 3] * V; lg += A[i0 * 3 + 1] * W + A[i1 * 3 + 1] * U + A[i2 * 3 + 1] * V; lb += A[i0 * 3 + 2] * W + A[i1 * 3 + 2] * U + A[i2 * 3 + 2] * V; }
        if (sunOn) { const fc = hnx * dx + hny * dy + hnz * dz > 0 ? -1 : 1; let nd_ = (hnx * sun[0] + hny * sun[1] + hnz * sun[2]) * fc; const thin = M[i0] === leaf || M[i0] === cloth; if (nd_ < 0 && thin) nd_ *= -.45; if (nd_ > .001) { const hx = X + dx * T, hy = Y + dy * T, hz = Z + dz * T, e = .006 * fc; const sg = (hnx * sun[0] + hny * sun[1] + hnz * sun[2]) > 0 ? Math.abs(e) : -Math.abs(e); if (!trace(hx + hnx * sg, hy + hny * sg, hz + hnz * sg, sun[0], sun[1], sun[2], 400, true, mk)) { lr += sc[0] * nd_; lg += sc[1] * nd_; lb += sc[2] * nd_; } } }
        R += cr * lr; Gg += cg * lg; Bb += cb * lb; }
      R /= spp; Gg /= spp; Bb /= spp;
      for (const L of lights) { const n = 6; for (let q = 0; q < n; q++) { const a1 = rnd() * 6.283, c1 = rnd() * 2 - 1, s1 = Math.sqrt(1 - c1 * c1), w = L.w || [0, 0]; const lx = L.p[0] + s1 * Math.cos(a1) * L.r + (rnd() - .5) * w[0] - ox, ly = L.p[1] + c1 * L.r - oy, lz = L.p[2] + s1 * Math.sin(a1) * L.r + (rnd() - .5) * w[1] - oz, d2 = lx * lx + ly * ly + lz * lz, d = Math.sqrt(d2); let c = (lx * nx + ly * ny + lz * nz) / d; if (c <= 0) { if (two) c *= -.4; else continue; } if (L.dn) c *= Math.max(0, ly / d) ; if (c <= 0 || trace(ox, oy, oz, lx / d, ly / d, lz / d, d - .05 - L.r, true, mk)) continue; const f = c / (d2 + .02) / n; R += L.c[0] * f; Gg += L.c[1] * f; Bb += L.c[2] * f; } }
      B[i * 3] = R; B[i * 3 + 1] = Gg; B[i * 3 + 2] = Bb; }
    parentPort.postMessage(1);
  });
}
