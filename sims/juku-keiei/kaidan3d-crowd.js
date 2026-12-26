// 学年の階段：生徒の群れ。1人ずつの場所・しぐさ・動きを計算し、着る部品だけを1つの形にまとめて、1回で描く
import { THREE, HS, DS, KS, Zr, Sr, blend, sm3, PV_, PF_ } from './kaidan3d-gl.js';
import { sin, cos, min, max, abs, sqrt, PI, TAU, hypot, floor, round, cl, mix, sm, rng, hash } from './kaidan3d-geo.js';
import { NB, kidParts, wear } from './kaidan3d-kid.js';
import { PV, GES, FORM, gesture, legs, walkPose, solve } from './kaidan3d-pose.js';
import { GY, GZ } from './kaidan3d-set.js';
export const NP = 216, WARM = [1, .67, .30], AKA = [1, .52, .16];
const GIRL = new Set('さくら みゆ ゆい ななみ ことね えみ あおい まお かずみ りん はるか あやか みさき しおり めぐみ ちひろ なつき れいな ゆうか ももか さやか まい あんな かおり ひなた めい つむぎ いちか ひまり すず ゆあ こはる みお さな のあ ほのか りこ あん かほ まな みつき わかな ゆづき れな ちなつ ももね かれん さほ なお いろは えま ふうか しおん あやね あかり'.split(' ')), BOY = new Set('ゆうと れん そうた たくみ けんじ だいち しょう りく こうき はやと なおき つばさ じゅん まこと いっせい かいと はると みなと そら いつき ゆうま あおと かなた りくと けいた はやて たいが しゅん ともき ゆうせい こうた れお かける ひろと だいき あさひ りょうた まひろ つかさ げん しょうた なぎ いぶき せな たける ゆうき'.split(' '));
const guess = n => { const s = String(n).replace(/[（(].*/, '').trim(), last = s.split(/[\s　]+/).pop(); for (const k of [s, last]) { if (GIRL.has(k)) return true; if (BOY.has(k)) return false; } for (const k of GIRL) if (k.length > 1 && s.endsWith(k)) return true; for (const k of BOY) if (k.length > 1 && s.endsWith(k)) return false; return /[かなみりこえのねほさい香奈美里子恵乃菜花]$/.test(s); };
export const eo = t => t * t * (3 - 2 * t);
export const SZ = g => .865 + g * .0385, HD = g => 1.25 - g * .019;   // 学年ごとの、体の大きさと、頭の大きさ
let UID = 1;

export class Crowd {
  constructor(v) {
    this.v = v; const T = THREE, dt = (w, h, a, t) => { const x = new T.DataTexture(a, w, h, T.RGBAFormat, t); x.minFilter = x.magFilter = T.NearestFilter; x.needsUpdate = true; return x; };
    this.B = new Float32Array(NB * 12 * NP); this.I = new Float32Array(16 * NP); this.C = new Uint8Array(64 * NP); this.bt = dt(NB * 3, NP, this.B, T.FloatType); this.it = dt(4, NP, this.I, T.FloatType); this.ct = dt(16, NP, this.C, T.UnsignedByteType);
    const U = this.U = v.st.U; Object.assign(U, { uBt: { value: this.bt }, uIt: { value: this.it }, uCt: { value: this.ct } }); this.mat = blend(sm3({ vertexShader: PV_, fragmentShader: PF_, uniforms: U, side: T.DoubleSide })); this.geo = new T.BufferGeometry(); this.cap = this.ci = 0; this.m = new T.Mesh(this.geo, this.mat); this.m.frustumCulled = false; this.m.renderOrder = 5; this.m.matrixAutoUpdate = false; v.st.scene.add(this.m); this.pt = {};
    this.L = []; this.free = Array.from({ length: NP }, (_, i) => NP - 1 - i); this.rows = Array.from({ length: 9 }, () => [[], []]); this.dirty = true; this.sp = .9; this.lines = 1; this.xa = 0; this.season = 'spring'; this.vt = new Float32Array(PV); this.tmp = new Float32Array(3); this.tris = 0; this.foc = -1; this.flare = 1;
  }
  parts(q) { if (this.pt[q]) return this.pt[q]; const P = kidParts(q), o = {}; for (const k in P) { const p = P[k], n = p.n, a = new Int16Array(n * 4), b = new Int8Array(n * 4); for (let i = 0; i < n; i++) { for (let j = 0; j < 3; j++) { a[i * 4 + j] = cl(p.P[i * 3 + j], -2.3, 2.3) * 14000; b[i * 4 + j] = p.N[i * 3 + j] * 127; } } o[k] = { n, ni: p.ni, P: a, N: b, B: p.B, Q: p.Q, I: p.I }; } return this.pt[q] = o; }
  // 学年と名前から、1人つくる
  make(gr, o = {}) {
    if (!this.free.length) return null; const id = this.free.pop(), seed = o.name ? hash(o.name) % 9973 : (UID * 137 + 11) % 9973; UID++; const r = rng(seed * 31 + 7), f = o.f ?? (o.name ? guess(o.name) : r() < .5);
    const p = { id, uid: UID, gr, cnt: -1, name: o.name || '', tag: !!o.name, akari: !!o.akari || o.name === 'あかり', f, seed, sd: r() * 7, r, x: 0, y: 0, z: 0, ry: 0, rx: 0, rz: 0, s: 1, hd: 1.2, sit: 1, ph: r() * 6, wk: 0, fade: 1, glow: 0, li: 1, side: 0, k: 0, ges: 0, g0: 0, gk: 1, gt: 1 + r() * 9, w: 1, act: null, blink: r() * 5, v: new Float32Array(PV), va: new Float32Array(PV), vb: new Float32Array(PV), L: [0, 0, 0], prop: r() < (gr < 3 ? .30 : .62) ? (r() < .5 ? 'book' : 'note') : '', wg: -1, dead: 0, stay: 0, early: 0, form: 0, fr: r(), lg: new Float32Array(12), lt: new Float32Array(12) };
    this.dress(p, gr); legs(p.form, p.v, p.lg); this.L.push(p); this.dirty = true; return p;
  }
  dress(p, gr) { p.wg = gr; const w = p.akari ? { hair: 'hBob', pin: 0xffb347, uni: 1 } : {}; p.we = wear(gr, p.f, p.seed, this.season, { ...w, prop: p.prop }); if (p.akari) { p.we.C[1] = 0x35261f; p.we.C[0] = 0xf6d0b2; p.we.P = p.we.P.filter(k => k !== 'capY' && k !== 'knit' && k !== 'glass'); if (gr < 3) p.we.C[2] = 0xf0b83c; } for (let i = 0; i < 16; i++) { const c = p.we.C[i], j = (p.id * 16 + i) * 4; this.C[j] = c >> 16 & 255; this.C[j + 1] = c >> 8 & 255; this.C[j + 2] = c & 255; this.C[j + 3] = 255; } this.ct.needsUpdate = true; this.dirty = true; p.s1 = SZ(gr); p.hd1 = HD(gr); this.pose(p); }
  // すわり方：スカートの子は、正座か、足を下げる。ズボンの子は、あぐら・ひざをかかえる・足を下げる（こみあっている時は、ひざをかかえる）
  pose(p) { const sk = p.we.P.includes('skirtK'), r = p.fr; p.form = sk ? (r < .84 ? 3 : 0) : r < .48 ? (this.sp * (this.sq || 1) > .66 ? 2 : 1) : r < .90 ? 1 : 0; }
  kill(p) { if (p.dead) return; p.dead = 1; const R = this.rows; for (const r of R) for (const s of r) { const i = s.indexOf(p); if (i >= 0) s.splice(i, 1); } const i = this.L.indexOf(p); if (i >= 0) this.L.splice(i, 1); this.free.push(p.id); this.dirty = true; }
  // 席：まん中の石段から外へ。短いほうの側のはしにすわる
  seatIn(p, gr, side) { this.leaveSeat(p); const R = this.rows[gr]; side ??= R[0].length <= R[1].length ? 0 : 1; p.gr = gr; p.side = side; R[side].push(p); return p; }
  leaveSeat(p) { for (const r of this.rows) for (const s of r) { const i = s.indexOf(p); if (i >= 0) s.splice(i, 1); } }
  count(gr) { let n = 0; for (const p of this.L) if (p.cnt === gr) n++; return n; }
  here(gr) { return this.rows[gr][0].length + this.rows[gr][1].length; }
  zAt(x) { return KS * x * x; }
  seat(gr, side, k, o = {}, p = null) { const g = side ? 1 : -1, two = this.lines > 1, c = two ? k >> 1 : k, b = two && (k & 1), sc = this.kr[gr + 1], x = this.xa + g * (.86 + (c + (b ? .5 : 0)) * this.sp) * sc; o.x = x; o.y = gr * HS + (b ? .30 * this.bench : 0); o.z = Zr(gr) - (b ? .72 : p ? FORM[p.form].back * p.s : .4) + this.zAt(x); o.ry = -2 * KS * x * 1.6; o.b = b; return o; }
  ground(x, z, gr) { const d = abs(x - this.xa), zz = z - this.zAt(x); if (d > .62) return gr * HS; const t = (-zz) / DS, y = floor(t * 4 + 1e-3) / 4 * HS, y0 = gr * HS; return max(y0, min(y, 9 * HS)); }
  slope(z, x) { const t = -(z - this.zAt(x)) / DS; return cl(t, -1, 9) * HS + .015; }

  /* しぐさを選ぶ */
  next(p, i, S) { const r = Math.random, g = p.gr, u = r(); let k; const nb = S?.[p.k + 1]; if (nb && !nb.act && nb.gk >= 1 && u < .20 && nb.ges !== GES.talk && this.lines === 1) { const w = p.side ? 1 : -1, t = 5 + r() * 6; this.to(p, GES.talk, w, t); this.to(nb, GES.talk, -w, t); return; } const c = g < 3 ? [[0, 30], [7, 30], [4, 14], [5, 9], [8, 4], [3, 5], [p.prop === 'note' ? 6 : 1, 14]] : [[0, 26], [p.prop === 'note' ? 6 : 1, 40], [4, 12], [7, 9], [3, 8], [5, 5]]; let s = r() * 100, q = 0; for (const [a, b] of c) { q = a; if ((s -= b) < 0) break; } if ((q === 1 || q === 6) && !p.prop) q = 0; this.to(p, q, p.side ? (r() < .5 ? 1 : -1) : (r() < .5 ? 1 : -1), 6 + r() * 9); }
  to(p, g, w, t) { p.va.set(p.v); p.g0 = p.ges; p.gk = 0; p.ges = g; p.w = w || 1; p.gt = t; }

  // 1コマすすめる
  step(dt, t, calm) {
    const v = this.vt, SQ = this.sq0 ||= {}; for (let g = 0; g < 9; g++) for (let s = 0; s < 2; s++) { const S = this.rows[g][s]; for (let k = 0; k < S.length; k++) S[k].k = k; }
    for (let i = this.L.length - 1; i >= 0; i--) {
      const p = this.L[i]; if (p.dead) continue; const tg = p.s1, th = p.hd1; p.s += (tg * (this.sq ?? 1) - p.s) * (p.act ? 1 - Math.exp(-dt * 5) : min(1, dt * 6)); p.hd += (th - p.hd) * min(1, dt * 6);
      if (p.act) { p.act.t += dt; if (p.act.f(p.act.t, dt, p) === true) { const n = p.act.next; p.act = null; n?.(p); } if (p.dead) continue; }
      if (!p.act) { const q = this.seat(p.gr, p.side, p.k, SQ, p), k = 1 - Math.exp(-dt * 6.5); if (hypot(q.x - p.x, q.y - p.y) < .004) { p.x = q.x; p.y = q.y; p.z = q.z; } else { p.x += (q.x - p.x) * k; p.y += (q.y - p.y) * k; p.z += (q.z - p.z) * k; } p.ry += (q.ry - p.ry) * k; p.rx = p.rz = 0; p.sit = 1; p.wk = 0; if (p.fl > 0) { p.fl = max(0, p.fl - dt * 1.9); p.glow = p.fl * .9; } if (!calm) { p.gt -= dt; if (p.gt < 0 && p.gk >= 1) this.next(p, i, this.rows[p.gr][p.side]); } }
      // しぐさをまぜる
      if (p.sit > .02) { gesture(p.ges, t, p.sd, p.w, p.vb, p.form); if (p.gk < 1) { p.gk = min(1, p.gk + dt * 1.5); const k = eo(p.gk); for (let j = 0; j < PV; j++) p.v[j] = p.va[j] + (p.vb[j] - p.va[j]) * k; } else p.v.set(p.vb); }
      let o = p.v; if (p.sit < .98) { walkPose(p.ph, p.wk, t, p.sd, v, p.up || 0); if (p.reach) { const h = p.reach; v[7] = mix(v[7], -.055, h); v[10] = mix(v[10], .055, h); v[8] = mix(v[8], .74, h); v[11] = mix(v[11], .74, h); v[9] = mix(v[9], .06, h); v[12] = mix(v[12], .06, h); v[13] = 0; v[14] = mix(v[14], .80, h); v[15] = mix(v[15], .07, h); v[4] = mix(v[4], -.42, h); v[25] = mix(1, 1.5, h); v[21] = v[22] = 0; } const k = eo(cl(p.sit)); for (let j = 0; j < PV; j++) v[j] = v[j] + (o[j] - v[j]) * k; o = v; }
      legs(p.form, o, p.lt); { const k = p.gk < 1 || p.act ? 1 - Math.exp(-dt * 9) : 1; for (let j = 0; j < 12; j++) p.lg[j] += (p.lt[j] - p.lg[j]) * k; }
      p.blink -= dt; if (p.blink < 0) p.blink = 2 + Math.random() * 4.5; const eye = calm ? o[26] : p.blink < .12 ? min(o[26], .08) : o[26];
      solve(p, o, this.B, p.id * NB * 12, p.L, 0); const I = this.I, j = p.id * 16, c = p.akari ? AKA : WARM, li = p.li * o[25] * this.flare * (p.akari ? 1.22 : 1) * (calm ? 1 : 1 + .035 * sin(t * 7.3 + p.sd * 9) * sin(t * 3.1 + p.sd * 5)); p.lit = li;
      I[j] = p.L[0]; I[j + 1] = p.L[1]; I[j + 2] = p.L[2]; I[j + 3] = li * 1.15; I[j + 4] = c[0]; I[j + 5] = c[1]; I[j + 6] = c[2]; I[j + 7] = .072 * p.s; const zz = p.z - this.zAt(p.x), rr = cl(floor(p.y / HS + .30), -1, 9); I[j + 8] = p.x; I[j + 9] = Sr(rr) + HS + cl(Zr(rr) - zz, .02, 1.2); I[j + 10] = p.fade; I[j + 11] = p.glow; I[j + 12] = eye; I[j + 13] = o[27]; I[j + 14] = p.sd; I[j + 15] = p.form * 10 + p.sit;
    }
    this.bt.needsUpdate = this.it.needsUpdate = true;
  }
  // 描く形を作り直す（着がえ・出入りの時だけ）
  pack() {
    if (!this.dirty) return; this.dirty = false; const L = this.L, N = L.length, lite = this.v.lite; // 1人あたりの三角形の見こみ（粗い・ふつう・細かい）。画面の中で小さい時は、粗い形でじゅうぶん
    const CO = [1150, 2450, 5600]; let bud = globalThis.KBUD ?? ((lite ? 45000 : this.v.q > 1 ? 56000 : 86000) + (this.foc >= 0 && !lite ? 50000 : 0)); const near = p => this.foc >= 0 && abs(p.gr - this.foc) < 1; const A = [...L].sort((a, b) => near(b) - near(a) || (b.akari - a.akari) || b.tag - a.tag || a.gr - b.gr); let rest = N;
    for (const p of A) { rest--; let q = -1; if (!lite && near(p) && bud - CO[2] > rest * CO[0]) q = 1; else if (bud - CO[1] > rest * CO[0]) q = 0; p.lod = q; bud -= CO[q + 1]; }
    let nv = 0, ni = 0; const J = []; for (const p of L) { const T = this.parts(p.lod); for (const k of p.we.P) { const a = T[k]; if (a) { J.push([a, p.id, p.we.plaid && k.startsWith('skirt')]); nv += a.n; ni += a.ni; } } }
    if (nv > this.cap || ni > this.ci || !this.aP) { const n = this.cap = max(4000, round(nv * 1.3)), m = this.ci = max(12000, round(ni * 1.3)), BA = THREE.BufferAttribute; this.geo.dispose(); this.geo = this.m.geometry = new THREE.BufferGeometry(); const at = (nm, a, s, z) => { const b = new BA(a, s, z); b.setUsage(THREE.DynamicDrawUsage); this.geo.setAttribute(nm, b); return b; }; this.aP = at('aP', new Int16Array(n * 4), 4, false); this.aN = at('aN', new Int8Array(n * 4), 4, true); this.aB = at('aB', new Uint8Array(n * 4), 4, false); this.aQ = at('aQ', new Uint8Array(n * 4), 4, false); this.ix = new BA(new Uint32Array(m), 1); this.ix.setUsage(THREE.DynamicDrawUsage); this.geo.setIndex(this.ix); }
    let v = 0, i = 0; const P = this.aP.array, I = this.ix.array; for (const [a, id, pl] of J) { P.set(a.P, v * 4); for (let k = v * 4 + 3, e = (v + a.n) * 4; k < e; k += 4) P[k] = id; this.aN.array.set(a.N, v * 4); this.aB.array.set(a.B, v * 4); this.aQ.array.set(a.Q, v * 4); if (pl) { const Q = this.aQ.array; for (let k = v * 4 + 3, e = (v + a.n) * 4; k < e; k += 4) Q[k] += 5; } const S = a.I; for (let k = 0; k < a.ni; k++) I[i + k] = S[k] + v; v += a.n; i += a.ni; }
    for (const b of [this.aP, this.aN, this.aB, this.aQ]) { b.clearUpdateRanges?.(); b.addUpdateRange?.(0, nv * 4); b.needsUpdate = true; } this.ix.clearUpdateRanges?.(); this.ix.addUpdateRange?.(0, ni); this.ix.needsUpdate = true; this.geo.setDrawRange(0, ni); this.tris = ni / 3;
  }

  /* ── 動き ── */
  // 席にふわっと現れる
  appear(p, d = 0) { const q = this.seat(p.gr, p.side, this.rows[p.gr][p.side].indexOf(p), {}, p); Object.assign(p, { x: q.x, y: q.y, z: q.z, ry: q.ry, sit: 1, fade: 0, li: 0, s: p.s1, hd: p.hd1 }); p.act = { t: -d, f: (t, dt) => { const q = this.seat(p.gr, p.side, p.k, {}, p); p.x = q.x; p.y = q.y; p.z = q.z; p.ry = q.ry; if (t < 0) return; if (p.cnt < 0) p.cnt = p.gr; const k = cl(t / .55); p.li = k; p.fade = k; p.glow = (1 - k) * .9; if (k >= 1) { p.glow = 0; return true; } } }; }
  vanish(p, d = 0) { this.leaveSeat(p); p.out = 1; p.act = { t: -d, f: t => { if (t < 0) return; p.cnt = -1; p.tag = false; const k = cl(t / .5); p.li = 1 - k; p.fade = 1 - k; if (k >= 1) { this.kill(p); return; } } }; }
  // 1つ上（下）の段へ、灯りに持ち上げられて、とびうつる
  hop(p, gr, d = 0, { dress = null, on = null } = {}) {
    const a = { x: p.x, y: p.y, z: p.z, ry: p.ry }, T1 = .42, T2 = .82, T3 = .46; let sw = 0; p.tm = T1 + T2 + T3 + d;
    p.act = { t: -d, f: (t, dt) => { if (t < 0) { return; } const q = this.seat(p.gr, p.side, p.k, {}, p), up = q.y > a.y - .01; if (t < T1) { const k = eo(t / T1); p.reach = k; p.sit = 1 - k; p.x = a.x; p.y = a.y + .10 * k + .30 * k * k; p.z = a.z - .10 * k; p.li = 1 + .5 * k; p.glow = .10 * k; } else if (t < T1 + T2) { const k = (t - T1) / T2, e = eo(k), yy = up ? eo(cl(k * 1.35)) : eo(cl(k * 1.25 - .25)), zz = up ? eo(cl(k * 1.4 - .4)) : eo(cl(k * 1.4)); p.x = mix(a.x, q.x, e); p.y = mix(a.y + .40, q.y + .42, yy) + sin(k * PI) * .24; p.z = mix(a.z - .10, q.z - .06, zz); p.ry = mix(a.ry, q.ry, e); p.sit = 0; p.reach = 1; p.up = 0; p.li = 1.5; if (!sw && k > .5) { sw = 1; p.cnt = p.gr; if (dress != null) { this.dress(p, dress); p.fl = 1; } on?.(p); } if (p.fl) p.fl = max(0, p.fl - dt * 2.2); p.glow = .10 + (p.fl || 0) * 1.1; } else { const k = eo(cl((t - T1 - T2) / T3)); p.fl = 0; p.x = q.x; p.y = mix(q.y + .42, q.y, k); p.z = mix(q.z - .06, q.z, k); p.ry = q.ry; p.sit = k; p.reach = 1 - k; p.li = mix(1.5, 1, k); p.glow = .10 * (1 - k); if (k >= 1) { p.reach = 0; p.glow = 0; p.li = 1; return true; } } }, next: () => { p.gt = .5 + Math.random() * 4; } };
  }
  // 段の上を歩く道のり。pts=[[x,z,段]…]
  walk(p, pts, sp, done, { fadeIn = 0, d = 0, on = null } = {}) {
    const D = [0]; let L = 0; for (let i = 1; i < pts.length; i++) { L += hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]); D.push(L); }
    p.act = { t: -d, next: () => done?.(p), f: (t, dt) => {
      if (t < 0) return; const s = min(L, t * sp); let i = 1; while (i < pts.length - 1 && D[i] < s) i++; const A = pts[i - 1], B = pts[i], k = cl((s - D[i - 1]) / max(D[i] - D[i - 1], 1e-4)), x = mix(A[0], B[0], k), z = mix(A[1], B[1], k), up = B[2] === 'up'; p.x = x; p.z = z; const gy = up ? this.slope(z, x) : this.ground(x, z, B[2]); p.y += (gy - p.y) * min(1, dt * 14);
      const a = Math.atan2(B[0] - A[0], B[1] - A[1]); let da = a - p.ry; da = Math.atan2(sin(da), cos(da)); p.ry += da * min(1, dt * 9); p.wk += (1 - p.wk) * min(1, dt * 8); p.ph += dt * sp * 3.1 / p.s; p.up = up ? 1 : 0; p.sit = max(0, p.sit - dt * 5); if (fadeIn) { const f = cl(t / fadeIn); p.fade = f; p.li = f; } on?.(p, t, dt); return s >= L;
    } };
  }
  sitDown(p, T = .55, cb) { const a = { x: p.x, y: p.y, z: p.z, ry: p.ry }; p.act = { t: 0, f: (t, dt) => { const q = this.seat(p.gr, p.side, p.k, {}, p), k = eo(cl(t / T)); let da = q.ry - a.ry; da = Math.atan2(sin(da), cos(da)); p.ry = a.ry + da * eo(cl(k * 1.6)); p.x = mix(a.x, q.x, k); p.z = mix(a.z, q.z, k); p.y = mix(a.y, q.y, k) + sin(k * PI) * .10; p.sit = eo(cl(k * 1.3 - .3)); p.wk *= 1 - min(1, dt * 8); if (k > .55 && p.cnt < 0) p.cnt = p.gr; if (k >= 1) { p.up = 0; p.wk = 0; return true; } }, next: () => cb?.() }; }
  dispose() { this.geo.dispose(); this.mat.dispose(); this.bt.dispose(); this.it.dispose(); this.ct.dispose(); }
}
