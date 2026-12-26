// 塾の街：地図（道・川・線路・学校・敷地・人の通り道）。まっすぐな碁盤の上で考えて、最後にゆるく曲げる
import { rng, clamp, lerp, TAU } from './town3d-geo.js';
export const HX = 24, HZ = 19;                       // 街の半分の幅と奥行き（この外も、家と灯りが続く）
export const RAIL = -11.6, WTY = -.42;               // 線路の位置（碁盤の上）・水面の高さ
export const WID = [0, .98, 1.5, 2.9, 1.5, .6], SID = [0, 0, .34, .5, 0, 0];   // 道の幅と歩道の幅（1細い道 2ふつう 3大通り 4アーケード 5遊歩道）
const half = t => WID[t] / 2 + SID[t];

export class Plan {
  constructor({ seed = 7, urban = .6, loc = 'ekimae' }) {
    this.seed = seed; this.urban = urban; this.loc = loc; const r = this.r = rng(seed * 7919 + 11), rr = (a, b) => a + r() * (b - a); this.mir = r() < .5 ? -1 : 1; this.flipZ = false;
    // 曲がり方：街のふちでは曲げない
    this.wa = rr(1.0, 1.6); this.wp = r() * TAU; this.wf = rr(.12, .16); this.wb = rr(.7, 1.15); this.wq = r() * TAU; this.wg = rr(.10, .14);
    const j = k => rr(-k, k), U = this.U = [-HX, -19.3 + j(.35), -14.7 + j(.35), -10.1 + j(.25), -5.5 + j(.2), -.9, 3.7 + j(.2), 8.1, 13, 18.3 + j(.5), HX], V = this.V = [-HZ, -15.2, -7.3, -3.1 + j(.25), 1 + j(.2), 5.2 + j(.25), 9.9, 14.5 + j(.3), HZ];
    // 道の種類
    const tv = this.tv = U.map((_, i) => V.slice(1).map((_, k) => i < 1 || i > 9 ? 0 : 1)), th = this.th = V.map((_, k) => U.slice(1).map((_, i) => k < 1 || k > 7 ? 0 : 1));
    for (let k = 0; k < 8; k++) { tv[3][k] = 2; tv[5][k] = k < 2 ? 0 : k < 6 ? 2 : 1; } for (const i of [1, 2, 4, 5, 7, 8]) tv[i][1] = 0; tv[4][2] = tv[4][3] = 4; tv[9][1] = 1; tv[6][1] = 1;
    for (let i = 0; i < 10; i++) { th[2][i] = th[4][i] = 2; th[6][i] = 3; } for (const k of [1, 3, 5, 7]) th[k][7] = 0; if (r() < .5) th[2][7] = 0;
    // 大きな区画：学校4つ・団地・公園・神社。まちごとに入れかわる
    const Z = this.zone = {}, swap = r() < .5; const big = (nm, c0, c1, k0, k1) => { for (let i = c0 + 1; i <= c1; i++) for (let k = k0; k <= k1; k++) tv[i][k] = 0; for (let k = k0 + 1; k <= k1; k++) for (let i = c0; i <= c1; i++) th[k][i] = 0; const z = { nm, c0, c1, k0, k1 }; Z[nm] = z; return z; };
    this.special = []; const add = (...a) => this.special.push(big(...a)), jr = swap ? 4 : 2, el = swap ? 2 : 3; add('park', 6, 6, 4, 5); add('chu', 0, 1, jr, jr + 1); add('sho', 8, 8, el, el + 1); add('kou', 0, 1, 6, 7); add('dai', 8, 9, 6, 7);
    this.mine = { gakko: [1, jr - 1], jutaku: [2, 4], home: [2, 4], old: [2, 3], road: [5, 5], super: [3, 5] }[loc] || null; if (loc === 'super') tv[4][5] = 0;   // 自分の塾のます：奥までの深い敷地を1つ取る
    if (swap) { add('danchi', 0, 1, 0, 0); add('shrine', 9, 9, 0, 0); } else { add('danchi', 8, 9, 0, 0); add('shrine', 0, 0, 0, 0); }
    // 道がぜんぶつながっているか（切れた道には、人も車も入れない）
    const whole = () => { const adj = new Map(), L = (a, b) => { for (const [p, q] of [[a, b], [b, a]]) { if (!adj.has(p)) adj.set(p, []); adj.get(p).push(q); } }; for (let i = 1; i < 10; i++) for (let k = 0; k < 8; k++) if (tv[i][k]) L(i * 9 + k, i * 9 + k + 1); for (let k = 1; k < 8; k++) for (let i = 0; i < 10; i++) if (th[k][i]) L(i * 9 + k, i * 9 + 9 + k); const s = adj.keys().next().value, seen = new Set([s]), q = [s]; while (q.length) for (const b of adj.get(q.pop())) if (!seen.has(b)) { seen.add(b); q.push(b); } return seen.size === adj.size; }, cut = (A, i) => { const o = A[i]; A[i] = 0; if (!whole()) A[i] = o; };
    // 住宅地は、ところどころ道をぬいて丁字路にする
    const isB = (c, k) => this.special.some(z => c >= z.c0 && c <= z.c1 && k >= z.k0 && k <= z.k1); this.isB = isB;
    for (let i = 1; i < 10; i++) for (let k = 0; k < 8; k++) if (tv[i][k] === 1 && k !== 1 && i !== 7 && i !== 8 && r() < .20 && !isB(i, k) && !isB(i - 1, k)) cut(tv[i], k); for (let k = 1; k < 8; k++) for (let i = 0; i < 10; i++) if (th[k][i] === 1 && i !== 7 && !(this.mine && this.mine[0] === i && this.mine[1] + 1 === k) && r() < .16 && !isB(i, k) && !isB(i, k - 1) && (tv[i][k] || tv[i + 1]?.[k]) && (tv[i][k - 1] || tv[i + 1]?.[k - 1])) cut(th[k], i);
    // 交差点と道
    this.nd = []; this.ni = new Map(); this.ed = []; const node = (i, k) => { const q = i * 100 + k; if (!this.ni.has(q)) { this.ni.set(q, this.nd.length); this.nd.push({ i, k, u: U[i], v: V[k], e: [], out: i === 0 || i === 10 || k === 0 || k === 8 }); } return this.ni.get(q); };
    const edge = (a, b, ty, c, k, hz) => { const A = this.nd[a], B = this.nd[b], e = { id: this.ed.length, a, b, ty, w: WID[ty], c, k, hz, br: hz && c === 7 }; e.len = this.dist(A.u, A.v, B.u, B.v); this.ed.push(e); A.e.push(e.id); B.e.push(e.id); };
    for (let i = 1; i < 10; i++) for (let k = 0; k < 8; k++) if (tv[i][k]) edge(node(i, k), node(i, k + 1), tv[i][k], i, k, false); for (let k = 1; k < 8; k++) for (let i = 0; i < 10; i++) if (th[k][i]) edge(node(i, k), node(i + 1, k), th[k][i], i, k, true);
    this._sites(); this._gates(); this.riv = [9.22, 11.88]; const sq = this.W(-.9, RAIL + 2.55); this.sq = [sq[0], sq[1], this.ry(-.9, RAIL + 2.55, 0, 1)];   // 川の両岸・駅前広場
  }
  // 碁盤 → 世界
  W(u, v) { const p = clamp(u, -HX, HX), q = clamp(v, -HZ, HZ), a = 1 - (p / HX) ** 2, b = 1 - (q / HZ) ** 2; return [this.mir * (u + a * this.wa * Math.sin(q * this.wf + this.wp)), v + b * this.wb * Math.sin(p * this.wg + this.wq)]; }   // 街のふちから先は、まっすぐ
  dir(u, v, du, dv) { const e = .05, a = this.W(u - du * e, v - dv * e), b = this.W(u + du * e, v + dv * e), x = b[0] - a[0], z = b[1] - a[1], l = Math.hypot(x, z) || 1; return [x / l, z / l]; }
  ry(u, v, du, dv) { const d = this.dir(u, v, du, dv); return Math.atan2(d[0], d[1]); }   // 正面(+z)を du,dv に向ける回転
  dist(u0, v0, u1, v1) { let l = 0, p = this.W(u0, v0); for (let i = 1; i <= 4; i++) { const q = this.W(lerp(u0, u1, i / 4), lerp(v0, v1, i / 4)); l += Math.hypot(q[0] - p[0], q[1] - p[1]); p = q; } return l; }
  pts(e, t0 = 0, t1 = 1, n = 5) { const A = this.nd[e.a], B = this.nd[e.b], o = []; for (let i = 0; i <= n; i++) { const t = lerp(t0, t1, i / n); o.push(this.W(lerp(A.u, B.u, t), lerp(A.v, B.v, t))); } return o; }
  on(e, t) { const A = this.nd[e.a], B = this.nd[e.b]; return this.W(lerp(A.u, B.u, t), lerp(A.v, B.v, t)); }
  // 区画の中の広さ（道の幅を引いたもの）
  cell(c0, c1, k0, k1) { const { U, V, tv, th } = this, hv = i => Math.max(...Array.from({ length: k1 - k0 + 1 }, (_, q) => half(tv[i]?.[k0 + q] || 0))), hh = k => Math.max(...Array.from({ length: c1 - c0 + 1 }, (_, q) => half(th[k]?.[c0 + q] || 0))); return { u0: U[c0] + (c0 === 0 ? .25 : hv(c0) + .05), u1: U[c1 + 1] - (c1 === 9 ? .25 : hv(c1 + 1) + .05), v0: V[k0] + (k0 === 0 ? .25 : hh(k0) + .05), v1: V[k1 + 1] - (k1 === 7 ? .25 : hh(k1 + 1) + .05) }; }
  edgeAt(hz, c, k) { return this.ed.find(e => e.hz === hz && e.c === c && e.k === k); }
  _sites() {
    const { U, V, urban: ub, r } = this; this.sites = []; let id = 1;
    const put = (c, k, u0, u1, v0, v1, face, row) => {
      const uc = (u0 + u1) / 2, vc = (v0 + v1) / 2, F = { n: [0, -1], s: [0, 1], w: [-1, 0], e: [1, 0] }[face], ns = F[1] !== 0, e = ns ? this.edgeAt(true, c, face === 'n' ? k : k + 1) : this.edgeAt(false, face === 'w' ? c : c + 1, k), P = this.W(uc, vc); if (!e) return;
      const t = ns ? Math.min(.98, (uc - U[c]) / (U[c + 1] - U[c])) : (vc - V[k]) / (V[k + 1] - V[k]), ds = Math.hypot(uc + .9, vc + 8.6), big = e.ty === 3, arc = !ns ? 0 : (c === 3 || c === 4) && (k === 2 || k === 3) ? 1 : 0;
      this.sites.push({ id: id++, c, k, u0, u1, v0, v1, uc, vc, w: ns ? u1 - u0 : v1 - v0, d: ns ? v1 - v0 : u1 - u0, x: P[0], z: P[1], ry: this.ry(uc, vc, ...F), e: e.id, t, ds, big, arc, ns, row, ty: e.ty, east: c > 7, rim: Math.max(Math.abs(uc) / HX, Math.abs(vc) / HZ) });
    };
    for (let c = 0; c < 10; c++) for (let k = 0; k < 8; k++) {
      if (c === 7 || this.isB(c, k)) continue; const q = this.cell(c, c, k, k), N = k > 0 && this.th[k][c], S = k < 7 && this.th[k + 1][c], W = this.tv[c]?.[k], E = this.tv[c + 1]?.[k];
      if (k === 1) { if (this.th[1][c]) put(c, 1, q.u0, q.u1, q.v0, RAIL - 1.45, 'n', 0); if ((c < 4 || c > 5) && this.th[2][c]) put(c, 1, q.u0, q.u1, RAIL + 1.6, q.v1, 's', 1); continue; }
      if (this.mine && k === this.mine[1]) { if (this.loc === 'super' && (c === 3 || c === 4)) { if (c === 3) { const z = this.cell(3, 4, 5, 5); put(3, 5, z.u0, z.u1, z.v0, z.v1, 's', 1); } continue; } if (c === this.mine[0] && S) { put(c, k, q.u0, q.u1, q.v0, q.v1, 's', 1); continue; } }
      const m = (q.v0 + q.v1) / 2, side = W ? 'w' : 'e'; if ((k === 5 && S || k === 6 && N) && (r() < .5)) { put(c, k, q.u0, q.u1, q.v0, q.v1, k === 5 ? 's' : 'n', 1); continue; } if (N) put(c, k, q.u0, q.u1, q.v0, m - .04, 'n', 0); else if (W || E) put(c, k, q.u0, q.u1, q.v0, m - .04, side, 0); if (S) put(c, k, q.u0, q.u1, m + .04, q.v1, 's', 1); else if (W || E) put(c, k, q.u0, q.u1, m + .04, q.v1, side, 1);
    }
    // 敷地の使いみち
    for (const s of this.sites) { const ci = clamp(1.12 - s.ds / (4.5 + 9 * ub)) * (.45 + ub * .75), q = r(); s.ci = ci; s.use = s.arc ? 'shops' : s.big && s.d > 1.8 && q < .82 ? 'road' : ci > .40 ? 'office' : s.big ? (q < .5 ? 'road' : q < .68 ? 'office' : q < .8 ? 'apt' : 'house') : ci > .18 && q < .5 ? 'shops' : q < .05 + .30 * ub ? 'apt' : 'house'; if (ub < .46 && s.rim > .74 && !s.big && s.k !== 1 && r() < (.5 - ub) * 2.1) s.use = 'field'; if (!s.ns && s.use !== 'field') s.use = r() < .2 + .2 * ub ? 'apt' : 'house'; }
    for (const s of this.sites) s.use0 = s.use;
  }
  // 学校の門（どの道の、どこにあるか）と、子どもの家の目印。街の外へ続く道の場所も、ここで調べる
  //  門の横の位置 gx は、区画の真ん中からの碁盤の上のずれ（世界の横は mir をかける。建物を作る側と同じ値を使う）
  _gates() {
    const G = this.gate = {}, at = (nm, hz, c, k, t) => { const e = this.edgeAt(hz, c, k); if (!e) return; const [x, z] = this.on(e, t); G[nm] = { nm, e: e.id, t, x, z }; }, mid = z => (this.U[z.c0] + this.U[z.c1 + 1]) / 2, cu = u => { let c = 0; while (c < 9 && this.U[c + 1] < u) c++; return [c, (u - this.U[c]) / (this.U[c + 1] - this.U[c])]; };
    this.gx = { chu: 1.6, sho: -.5 }; for (const [nm, south] of [['chu', 0], ['sho', 1]]) { const z = this.zone[nm], [c, t] = cu(mid(z) + this.gx[nm]); at(nm, true, c, south ? z.k1 + 1 : z.k0, t); } at('kou', false, 2, 7, .30); at('dai', false, 8, 7, .30);
    // 家の目印：街じゅうに、なるべく散らして14か所
    const H = this.sites.filter(s => (s.use === 'house' || s.use === 'apt') && s.rim < .93), P = []; for (const z of this.special) if (z.nm === 'danchi') { const c = z.c0, e = this.edgeAt(true, c, z.k1 + 1); if (e) { const [x, y] = this.on(e, .8); P.push({ e: e.id, t: .8, x, z: y, w: 2.2 }); } }
    while (P.length < 14 && H.length) { let b = null, m = -1; for (const s of H) { let d = 1e9; for (const q of P) d = Math.min(d, Math.hypot(q.x - s.x, q.z - s.z)); const v = Math.min(d, 9) + (s.use === 'apt' ? 1.2 : 0) - s.rim * 1.5; if (v > m) { m = v; b = s; } } if (!b) break; H.splice(H.indexOf(b), 1); const [x, z] = this.on(this.ed[b.e], clamp(b.t, .1, .9)); P.push({ e: b.e, t: clamp(b.t, .1, .9), x, z, w: b.use === 'apt' ? 1.8 : 1, s: b.id }); } this.homes = P;
    // 街の外へ続く道：l＝左 r＝右（z の位置）、t＝奥 b＝手前（x の位置）
    const B = this.brd = { l: [], r: [], t: [], b: [] }; for (const n of this.nd) if (n.out) { const [x, z] = this.W(n.u, n.v), ty = Math.max(...n.e.map(i => this.ed[i].ty)), w = WID[ty], o = { p: 0, w, ty }; if (n.i === 0 || n.i === 10) { o.p = z; (x < 0 ? B.l : B.r).push(o); } else { o.p = x; (z < 0 ? B.t : B.b).push(o); } } for (const k in B) B[k].sort((a, b) => a.p - b.p);
    B.rail = [this.W(-HX, RAIL)[1], this.W(HX, RAIL)[1]]; if (this.mir < 0) B.rail.reverse(); B.rv = [this.W(9.22, -HZ)[0], this.W(11.88, -HZ)[0], this.W(9.22, HZ)[0], this.W(11.88, HZ)[0]];
  }
  // ---- 自分の店とライバルの場所。一度決めた場所は動かさない
  place(me, rivals, mem) {
    const S = this.sites, used = new Set(), take = (id, s) => { used.add(s.id); mem.set(id, s.id); return s; }, by = i => S.find(s => s.id === i), ok = s => !used.has(s.id) && s.ns && s.w > 2.6 && s.d > 1.35, out = new Map(), pick = f => { let b = null, m = 1e9; for (const s of S) { if (!ok(s)) continue; const v = f(s); if (v < m) { m = v; b = s; } } return b; };
    const fc = s => 1 - (Math.cos(s.ry) * .929 - Math.sin(s.ry) * .371), tall = q => q.use === 'office' || q.use === 'apt', front = (s, f) => { for (const q of S) { if (q === s) continue; const dx = q.x - s.x, dz = q.z - s.z, al = dz * .929 - dx * .371, ac = Math.abs(dx * .929 + dz * .371); if (al > .8 && al < 6.4 && ac < (q.w + s.w) * .5) f(q, al); } }, hid = s => { let n = 0; front(s, (q, al) => { if (tall(q)) n += al < 3.6 ? 1 : .5; }); return n; };
    const old = id => { if (!mem.has(id)) return null; const s = by(mem.get(id)); return s && !used.has(s.id) ? s : null; }, mk = me.loc + '|me'; if (this._mk !== mk) { mem.clear(); this._mk = mk; }
    // 自分の塾：場所の種類ごとに決めたます（駅前だけは、いちばんよい所を点数でえらぶ）
    const F = this.mine, L = me.loc, mine = F && L === this.loc ? S.find(s => s.c === F[0] && s.k === F[1] && s.row === 1 && s.ns) : null, sc = s => Math.abs(s.uc - 1.4) * .8 + Math.abs(s.vc + 8.6) * 1.6;
    const m = old('me') || mine || pick(s => fc(s) * 6 + hid(s) * .5 + sc(s)), mp = [m.x, m.z]; if (!mem.has('me')) front(m, q => { if (tall(q) && !used.has(q.id)) q.use = q.ci > .3 ? 'shops' : 'house'; }); take('me', m); out.set('me', m); for (const v of rivals) if (mem.has(v.id)) { const s = by(mem.get(v.id)); if (s && !used.has(s.id)) used.add(s.id); }
    const wide = { big: [2.5, 3.2, 2], chu: [2, 3.2, 2], eizo: [2, 3, 1.5], kobe: [1.6, 3, 1.5], jishu: [.8, 2.8, 1] };
    for (const v of rivals) {
      const o = mem.get(v.id); if (o !== undefined) { out.set(v.id, by(o)); continue; }
      const d = 23 * (1 - Math.exp(-Math.max(60, v.d || 500) / 820)) + 1.2, x = clamp(mp[0] + Math.cos(v.ang || 0) * d, -HX + 2.2, HX - 2.2), z = clamp(mp[1] + Math.sin(v.ang || 0) * d, -HZ + 1.8, HZ - 1.8), q = wide[v.kind];
      const s = pick(s => Math.hypot(s.x - x, s.z - z) + fc(s) * 1.8 + hid(s) * .8 + (q ? (s.ty >= 2 ? 0 : q[0]) + (s.w < q[1] ? q[2] : 0) : v.kind === 'ex' ? Math.max(0, 5.2 - Math.hypot(s.x - mp[0], s.z - mp[1])) * 2 + (s.w < 3 ? 1.5 : 0) : s.ty >= 2 ? 1.2 : 0) + this.crowd(s, used) + Math.max(0, Math.abs(s.x) - 17.5) * 2.2 + (s.use === 'conv' ? 3 : 0)); if (s) out.set(v.id, take(v.id, s));
    } return out;
  }
  crowd(s, used) { let c = 0; for (const q of this.sites) if (used.has(q.id) && q !== s) { const dx = q.x - s.x, dz = q.z - s.z, d = Math.hypot((dx * .929 + dz * .371) * 1.25, dz * .929 - dx * .371); if (d < 5) c += (5 - d) * 2.8; } return c; }   // となりどうしは少しはなす
  // 行き先（道の上の1点）までの近道。next[交差点] = 次に通る道の番号（-1＝着く道）
  tree(eid, t) {
    const n = this.nd.length, D = new Float32Array(n).fill(1e9), nx = new Int16Array(n).fill(-1), done = new Uint8Array(n), E = this.ed[eid]; D[E.a] = E.len * t; D[E.b] = E.len * (1 - t); nx[E.a] = nx[E.b] = eid;
    for (let q = 0; q < n; q++) { let b = -1, m = 1e8; for (let i = 0; i < n; i++) if (!done[i] && D[i] < m) { m = D[i]; b = i; } if (b < 0) break; done[b] = 1; for (const id of this.nd[b].e) { const e = this.ed[id], o = e.a === b ? e.b : e.a, w = m + e.len * (e.ty === 4 ? .8 : e.ty === 3 ? 1.1 : 1); if (w < D[o]) { D[o] = w; nx[o] = id; } } } return { e: eid, t, D, nx };
  }
}
