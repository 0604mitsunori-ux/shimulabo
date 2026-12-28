// 塾の街：窓の灯り。kids＝街に住む子ども（10年でへっていく）／hoshi＝あなたの塾を出た子（教室から飛んできて、家の窓にともる）
// 灯り1つ＝窓1つ。いまのカメラから、ほんとうに見える窓だけを選ぶので、画面に見える灯りの数が、渡された数と合う
import { THREE, K, PI, clamp, lerp, smooth, hash, rng, HGrid, all } from './town3d-geo.js';
import { HX, HZ } from './town3d-plan.js';
export const KN = 240, HMAX = 400;                 // いまの子ども＝240の灯り。卒業した子は400まで

// ---- 家の壁を書きとめる（建物を作る所から呼ぶ）。sk＝作らない面
export function walls(W, g, x, y, z, w, h, d, nc, nd, nf, k = g.k, sk = '') {
  const X = g.X, dir = (a, b) => { const p = X[0] * a + X[6] * b, q = X[2] * a + X[8] * b, l = Math.hypot(p, q) || 1; return [p / l, q / l]; }, a = x - w / 2, b = x + w / 2, c = z - d / 2, e = z + d / 2, f = (s, o, u, n, L, m) => { if (!sk.includes(s)) W.push({ k, rd: g.rd, id: g.id, o: g.at(...o), u: dir(...u), n: dir(...n), w: L, h, nc: m, nf }); };
  f('f', [a, y, e], [1, 0], [0, 1], w, nc); f('b', [b, y, c], [-1, 0], [0, -1], w, nc); f('l', [a, y, c], [0, 1], [-1, 0], d, nd); f('r', [b, y, e], [0, -1], [1, 0], d, nd);
}
// 窓の形（town3d-tex.js の壁の絵と同じ。ます4×4のくり返し）
const HT = [[0, 1, 2, 0], [2, 0, 1, 3], [1, 0, 0, 2], [0, 2, 1, 0]], HR = [[.17, .34, .83, .80], [.34, .44, .66, .77], [.14, .09, .86, .84]], rect = (k, i, j) => k === K.house ? HR[HT[j][i]] : k === K.apt ? [.08, .30, .73, .80] : i !== 3 ? [.06, .45, .58, .86] : [.33, .31, .67, .77];
export function windows(W) {
  const L = []; for (let wi = 0; wi < W.length; wi++) { const q = W[wi], rd = q.rd / 255, di = Math.floor(rd * 3.99), dj = Math.floor(rd * 15.9); for (let c = 0; c < q.nc; c++) for (let f = 0; f < q.nf; f++) { const r = rect(q.k, (c + di) % 4, (f + dj) % 4); if (!r) continue; const a = (c + (r[0] + r[2]) / 2) / q.nc * q.w; L.push({ x: q.o[0] + q.u[0] * a, y: q.o[1] + (f + (r[1] + r[3]) / 2) / q.nf * q.h, z: q.o[2] + q.u[1] * a, ry: Math.atan2(q.n[0], q.n[1]), nx: q.n[0], nz: q.n[1], w: (r[2] - r[0]) / q.nc * q.w, h: (r[3] - r[1]) / q.nf * q.h, id: q.id, wi, hid: 0, s: hash(L.length * .37 + 1.3, q.o[0]) }); } } return L;
}
// 玄関・ベランダ・庭木などにかくれる窓に、かくれぐあい（0〜1）をつける
const RAY = (() => { const o = []; for (const [y, p] of [[-.38, .30], [-.38, .62], [-.80, .44], [.04, .44]]) o.push([Math.sin(y) * Math.cos(p), Math.sin(p), Math.cos(y) * Math.cos(p)]); return o; })();
// near＝街の外の、庭つきの家（形の範囲と、壁の範囲）
export function* cover(L, g, near) {
  const by = new Map(), T = new Map(), { P, I, M } = g, ok = w => w.nz * .92 - w.nx * .37 > .1; if (near) { const own = []; near.forEach((n, k) => { for (let i = n.w0; i < n.w1; i++) own[i] = k + 1; const a = []; for (let i = n.i0; i < n.i1; i += 3) a.push(i); T.set(k + 1, a); }); for (const w of L) { const k = own[w.wi]; if (!k || !ok(w)) continue; let a = by.get(k); if (!a) by.set(k, a = []); a.push(w); } }
  else { for (const w of L) if (w.id && ok(w)) { let a = by.get(w.id); if (!a) by.set(w.id, a = []); a.push(w); } for (let i = 0; i < g.ni; i += 3) { const id = M[I[i] * 4 + 2]; if (!by.has(id)) continue; let a = T.get(id); if (!a) T.set(id, a = []); a.push(i); } }
  yield; const Q = new Float64Array(9 * 900); for (const [id, ws] of by) {
    yield;
    const ts = T.get(id) || []; for (const w of ws) { let n = 0; for (const i of ts) { const a = I[i] * 3, dx = P[a] - w.x, dy = P[a + 1] - w.y, dz = P[a + 2] - w.z; if (dx > 2.4 || dx < -2.4 || dz > 2.4 || dz < -2.4 || dy > 2.2 || dy < -1.4 || n >= 900) continue; let f = 0; for (let k = 0; k < 3; k++) { const v = I[i + k] * 3, X = P[v] - w.x, Y = P[v + 1] - w.y, Z = P[v + 2] - w.z, o = n * 9 + k * 3; Q[o] = X; Q[o + 1] = Y; Q[o + 2] = Z; if (X * w.nx + Z * w.nz > .035) f = 1; } n += f; }
      let hit = 0, all = 0; for (const s of [0, -.32, .32]) { const ox = w.nz * w.w * s, oz = -w.nx * w.w * s; for (const [a, b, c] of RAY) { all++; for (let i = 0; i < n; i++) { const o = i * 9, x0 = Q[o] - ox, y0 = Q[o + 1], z0 = Q[o + 2] - oz, ux = Q[o + 3] - Q[o], uy = Q[o + 4] - y0, uz = Q[o + 5] - Q[o + 2], vx = Q[o + 6] - Q[o], vy = Q[o + 7] - y0, vz = Q[o + 8] - Q[o + 2], px = b * vz - c * vy, py = c * vx - a * vz, pz = a * vy - b * vx, D = ux * px + uy * py + uz * pz; if (D < 1e-7 && D > -1e-7) continue; const u = -(x0 * px + y0 * py + z0 * pz) / D; if (u < 0 || u > 1) continue; const qx = -(y0 * uz - z0 * uy), qy = -(z0 * ux - x0 * uz), qz = -(x0 * uy - y0 * ux), v = (a * qx + b * qy + c * qz) / D; if (v < 0 || u + v > 1) continue; if ((vx * qx + vy * qy + vz * qz) / D > .04) { hit++; break; } } } } w.hid = hit / all; }
  }
}

const CA = [1.12, .47, .070], VARY = [[1, .560, .110], [1, .624, .147], [1, .700, .230], [1, .640, .175]];
export class Hoshi {
  constructor(v) {
    this.v = v; const N = this.N = 440, g = this.g = new THREE.InstancedBufferGeometry(), p = []; for (let k = 0; k < 3; k++) p.push(-.5, -.5, k, .5, -.5, k, .5, .5, k, -.5, .5, k); g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(p), 3)); g.setIndex([0, 1, 2, 0, 2, 3, 8, 9, 10, 8, 10, 11, 4, 5, 6, 4, 6, 7]);
    const at = (k, n) => { const a = new THREE.InstancedBufferAttribute(new Float32Array(N * n), n); a.setUsage(THREE.DynamicDrawUsage); g.setAttribute(k, a); return a; }; this.P = at('iP', 4); this.W = at('iW', 4); this.S = at('iS', 4); this.C = at('iC', 3); g.instanceCount = 0; g.boundingSphere = new THREE.Sphere(new THREE.Vector3(), 99); this.L = []; this.O = []; this.mode = ''; this.n = 0; this.cam = new THREE.PerspectiveCamera(30, 1, 1, 900);
  }
  // 街ができた時。B＝街の建物（壁の記録と形）、O＝街の外の家
  build(B, O) { all(this.buildG(B, O)); }
  *buildG(B, O) {
    const A = windows(B.walls); yield; const Z = windows(O.wl); yield; yield* cover(A, B.g); yield* cover(Z, O.g, O.near); yield; this.L = A.concat(Z); const G = this.G = new HGrid(46, 42, .32); for (const [x, z, w, d, h] of B.big) G.rect(x, z, w, d, 0, h); this.H = B.H; this.key = ''; this.mode = ''; this.n = 0; this.g.instanceCount = 0; B.walls = O.wl = null;
  }
  top(x, z) { return Math.abs(x) < HX && Math.abs(z) < HZ ? this.H.get(x, z) : this.G.get(x, z); }
  // カメラ q から見る時の、計算の道具（V＝画面への変換 X Y Z＝目の場所 seen＝手前の建物にかくれていないか）
  look(q) {
    const v = this.v, c = this.cam, cp = Math.cos(q.pit), H = v.h, W = v.w; c.fov = q.fov; c.aspect = W / H; c.position.set(q.T[0] + Math.sin(q.yaw) * cp * q.d, q.T[1] + Math.sin(q.pit) * q.d, q.T[2] + Math.cos(q.yaw) * cp * q.d); c.lookAt(...q.T); c.updateProjectionMatrix(); c.updateMatrixWorld(true); c.matrixWorldInverse.copy(c.matrixWorld).invert(); const V = new THREE.Matrix4().multiplyMatrices(c.projectionMatrix, c.matrixWorldInverse).elements, X = c.position.x, Y = c.position.y, Z = c.position.z;
    return { V, X, Y, Z, seen:  (x, y, z) => { const dx = X - x, dy = Y - y, dz = Z - z, l = Math.hypot(dx, dz), a = dx / l, b = dz / l, t = dy / l; for (let s = .30; s < l - 1; s += s < 6 ? .30 : .55) { const h = y + t * s; if (h > 8.6) break; if (this.top(x + a * s, z + b * s) > h - .02) return 0; } return 1; } };
  }
  // 卒業した子の街を見る場所えらび：灯りのともる窓が、近くにも遠くにも、いちばん多く見える所（cs＝場所の候補。先頭が基本の場所）
  scout(mk, cs, R, me) {
    let best = cs[0], top = -1e9; const hide = this.v.hide; for (const p of cs) {
      const { V, X, Y, Z, seen } = this.look(mk(...p)), at = (x, y, z) => { const k = V[3] * x + V[7] * y + V[11] * z + V[15]; return k < 1.5 ? null : [(V[0] * x + V[4] * y + V[8] * z + V[12]) / k, (V[1] * x + V[5] * y + V[9] * z + V[13]) / k]; }; let s = 0;
      for (let i = 0; i < this.L.length; i += 2) { const w = this.L[i]; if (w.id && hide.has(w.id)) continue; const dx = X - w.x, dy = Y - w.y, dz = Z - w.z, d = Math.hypot(dx, dy, dz); if ((dx * w.nx + dz * w.nz) / d < .2) continue; const q = at(w.x, w.y, w.z); if (!q || q[0] < R[0] || q[0] > R[1] || q[1] < R[2] || q[1] > R[3] || !seen(w.x + w.nx * .12, w.y, w.z + w.nz * .12)) continue; s += clamp(15 / d, .12, 1.7); }
      if (me) { const T = me.kan, q = at(T[0], T[1], T[2]), m = .10; if (!q || q[0] < lerp(R[0], R[1], m) || q[0] > lerp(R[1], R[0], m) || q[1] > lerp(R[3], R[2], .06) || !seen(T[0], T[1], T[2] + .6)) s *= .55; } s *= 1 - .012 * Math.hypot(p[0] - cs[0][0], p[1] - cs[0][1]); if (s > top) { top = s; best = p; }
    } return best;
  }
  // 目標のカメラから見える窓を、まんべんなく散る順にならべる（先にある灯りほど、最後まで残る）
  order(q, R) {
    const v = this.v, c = this.cam, hide = v.hide, H = v.h, W = v.w, mx = 8 / W, my = 8 / H, O = [], { V, X, Y, Z, seen } = this.look(q);
    this.L.forEach((w, i) => { if (w.id && hide.has(w.id)) return; const dx = X - w.x, dy = Y - w.y, dz = Z - w.z, d = Math.hypot(dx, dy, dz), fc = (dx * w.nx + dz * w.nz) / d; if (fc < .17) return; const k = V[3] * w.x + V[7] * w.y + V[11] * w.z + V[15]; if (k < 1.5) return; const sx = (V[0] * w.x + V[4] * w.y + V[8] * w.z + V[12]) / k, sy = (V[1] * w.x + V[5] * w.y + V[9] * w.z + V[13]) / k; if (sx < R[0] + mx || sx > R[1] - mx || sy < R[2] + my || sy > R[3] - my) return; if (!seen(w.x + w.nx * .12, w.y, w.z + w.nz * .12)) return; O.push({ w, i, px: sx * W / 2, py: sy * H / 2, d, m: (w.hid > .5 ? 1.9 : w.hid > .2 ? 1.25 : 1) * clamp(34 / d, .55, 1.35) * (.85 + .3 * w.s), u: hash(i * 1.7, 3.1) * .42 + clamp(d / 80) }); });
    // 遠くの家の灯り：見える窓が足りない時の分
    const far = []; { const r = rng(v.st.seed * 13 + 5); for (let i = 0; i < 1400 && far.length < 260; i++) { const sx = lerp(R[0] + mx * 2, R[1] - mx * 2, r()), a = q.yaw + PI + Math.atan(-sx * c.aspect * Math.tan(q.fov * PI / 360)), l = 46 * Math.exp(r() * 1.15), x = X + Math.sin(a) * l * 1.2, z = Z + Math.cos(a) * l * 1.2, y = .7 + r() * .8; if (Math.abs(x) < 47 && Math.abs(z) < 43) continue; const k = V[3] * x + V[7] * y + V[11] * z + V[15], py = (V[1] * x + V[5] * y + V[9] * z + V[13]) / k; if (k < 1 || py > R[3] - my || py < R[2] + my || !seen(x, y, z)) continue; far.push({ w: { x, y, z, ry: q.yaw, w: .34, h: .34, s: r(), far: 1 }, i: 1e5 + i, px: (V[0] * x + V[4] * y + V[8] * z + V[12]) / k * W / 2, py: py * H / 2, d: Math.hypot(X - x, Y - y, Z - z), m: .8, u: r() }); } }
    O.sort((a, b) => a.u - b.u); const out = [], area = Math.sqrt(W * (R[1] - R[0]) / 2 * H * (R[3] - R[2]) / 2 / HMAX), take = (S, r) => { const cell = r, M = new Map(), kk = (a, b) => (a + 4000) * 9000 + b + 4000, add = o => { const k = kk(Math.floor(o.px / cell), Math.floor(o.py / cell)); let a = M.get(k); if (!a) M.set(k, a = []); a.push(o); }; for (const o of out) add(o); return S.filter(o => { if (out.length >= HMAX) return true; const rr = r * o.m, n = Math.ceil(rr / cell), a = Math.floor(o.px / cell), b = Math.floor(o.py / cell); for (let i = a - n; i <= a + n; i++) for (let j = b - n; j <= b + n; j++) for (const p of M.get(kk(i, j)) || []) if (Math.hypot(p.px - o.px, p.py - o.py) < rr) return true; out.push(o); add(o); return false; }); };
    let S = O, r = area * 2.6; for (let k = 0; k < 16 && out.length < HMAX && S.length; k++) { S = take(S, Math.max(r, .5)); r *= .78; } this.near = out.length; if (out.length < HMAX) { let F = far; r = area * 1.2; for (let k = 0; k < 12 && out.length < HMAX && F.length; k++) { F = take(F, Math.max(r, .5)); r *= .72; } } return out;
  }
  ratio() { const s = this.v.st, y = clamp(+s.year || 0, 0, 10), K = s.kids, i = Math.min(9, Math.floor(y)), a = i < 1 ? 100 : K[i - 1], b = K[i]; return lerp(a, b, y - i); }
  col(j, ak) { const c = ak ? CA : VARY[j * 7 % 4], C = this.C.array; C[j * 3] = c[0]; C[j * 3 + 1] = c[1]; C[j * 3 + 2] = c[2]; }
  put(j, o, br, fly) { const w = o.w, i = j * 4, P = this.P.array, W = this.W.array; P[i] = w.x; P[i + 1] = w.y; P[i + 2] = w.z; P[i + 3] = w.ry; W[i] = w.w; W[i + 1] = w.h; W[i + 2] = fly ? 1 : 0; W[i + 3] = br * (w.far ? .8 : 1); }
  tim(j, a, b, c = 1e9, d = 1) { const i = j * 4, S = this.S.array; S[i] = a; S[i + 1] = b; S[i + 2] = c; S[i + 3] = d; }
  // 教室の窓（灯りが飛びはじめる所）
  home() { const c = this.v.byId?.get('me'); if (!c) return [0, 1, 0]; const s = Math.sin(c.ry || 0), k = Math.cos(c.ry || 0); return [c.p[0] + s * (c.hd + .1), Math.max(.6, c.top * .62), c.p[2] + k * (c.hd + .1)]; }
  pre(t, dt) {
    const v = this.v, X = v.X, vw = v.st.view, J = v.jump, U = v.U, m = vw === 'kids' || vw === 'hoshi' ? vw : '', life = v.life;
    if (m !== this.mode && (J || !this.mode || (this.mode === 'kids' ? X.kd : X.hs) < .05)) { this.mode = m; this.t0 = t; this.key = ''; } if (J) this.t0 = -1e3;
    if (life) { const w = this.mode === 'kids' && m === 'kids' ? this.ratio() / 100 : 1; life.kn = J || life.kn === undefined ? w : life.kn + clamp(w - life.kn, -(dt || 0) * .5, (dt || 0) * .5); }
    const M = this.mode; v.m.H.visible = !!M; if (!M) { this.g.instanceCount = this.n = 0; return; }
    // カメラや街が変わったら、見える窓を選びなおす（時間はそのまま。飛んでいる灯りは、飛びつづける）
    const key = [M, v.w, v.h, JSON.stringify(v.pad || 0), v.hide.size, v.ck, v.bk].join(); let fresh = 0; if (key !== this.key) { fresh = 1; this.key = key; const fo = v.fo; v.fo = 'all'; const g = v._goal(); v.fo = fo; this.O = this.order(g, v._safe()); }
    const kids = M === 'kids', want = Math.min(this.O.length, kids ? Math.round(KN * this.ratio() / 100) : Math.round(v.st.grads)), n = this.n, H = this.home(), dist = o => Math.hypot(o.w.x - H[0], o.w.z - H[2]), T0 = this.t0; U.uFrom.value.set(...H);
    if (fresh || want !== n) {
      if (kids) { const tot = Math.min(KN, this.O.length); for (let j = fresh ? 0 : n; j < (fresh ? tot : want); j++) { this.put(j, this.O[j], 1, 0); this.col(j, 0); if (j >= want) this.tim(j, -999, 1, -99, 1); else this.tim(j, fresh ? T0 + .15 + hash(j, 5) * 1.1 : J ? -999 : t + hash(j, 2) * .35, .45); } if (!fresh) for (let j = n - 1, i = 0; j >= want; j--, i++) { const o = j * 4, S = this.S.array; S[o + 2] = J ? -99 : t + hash(j, 9) * .5 + Math.min(i * .02, 1.2); S[o + 3] = J ? 1 : 1.5; } }   // へる：あとからえらんだ窓から、またたいて消える（電球のかげが残る）
      else { const a = fresh ? 0 : Math.min(n, want), L = []; for (let j = a; j < want; j++) L.push(j); L.sort((p, q) => dist(this.O[p]) - dist(this.O[q])); L.forEach((j, i) => { const o = this.O[j], ak = a === 0 && i === 0; this.put(j, o, ak ? 1.35 : 1.08, 1); this.col(j, ak); this.tim(j, J ? -999 : fresh ? T0 + .7 + 4.0 * (i / Math.max(1, L.length)) ** .72 + (i ? .5 : 0) : t + .2 + i * Math.min(.12, 4.2 / L.length), clamp(.85 + dist(o) * .040, .9, 2.4)); }); }   // 近い窓から順に、つぎつぎ飛んでいく
      this.n = want; for (const a of [this.P, this.W, this.S, this.C]) { a.clearUpdateRanges?.(); a.needsUpdate = true; }
    }
    this.g.instanceCount = kids ? Math.min(KN, this.O.length) : want; U.uHs.value.set(t, smooth(0, 1, kids ? X.kd : X.hs), 2 * Math.tan(v.cam.fov * PI / 360) / v.h, kids ? 0 : 1 + .95 * (1 - smooth(8, 130, v.st.grads)));   // 卒業した子が少ないうちは、1つ1つを大きくともす
  }
}
