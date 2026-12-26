// 教室の3D：天井の灯り（生徒1人＝電球1つ）。場所決め・ゆれ・ともる・消える・窓から街へ出ていく動きと、「上から見た光の地図」
import { THREE, rng, clamp, lerp, smooth } from './juku3d-geo.js';
const TAU = Math.PI * 2, N = 160, ND = 41, sin = Math.sin, cos = Math.cos, MW = 54, MH = 39, MX = -9.5, MZ = -8, MXW = 18, MZW = 13;
const G = n => 2.05 / (1 + .052 * n);   // 人数がふえても、部屋が白くならないように、1つぶんの光を弱める

// 電球の形。hi=近くで見る用。aK 0=コード 1=口金 2=光る線 3=ガラス
function shape(hi, glass) {
  const P = [], M = [], K = [], I = []; const v = (x, y, z, a, b, c, k) => (P.push(x, y, z), M.push(a, b, c), K.push(k), P.length / 3 - 1);
  const lathe = (L, seg, k) => { const o = P.length / 3; for (let i = 0; i < L.length; i++) { const a = L[Math.max(0, i - 1)], b = L[Math.min(L.length - 1, i + 1)]; let nr = -(b[1] - a[1]), ny = b[0] - a[0]; const l = Math.hypot(nr, ny) || 1; nr /= l; ny /= l; for (let j = 0; j <= seg; j++) { const t = j / seg * TAU; v(L[i][0] * cos(t), L[i][1], L[i][0] * sin(t), nr * cos(t), ny, nr * sin(t), k); } } for (let i = 0; i < L.length - 1; i++) for (let j = 0; j < seg; j++) { const a = o + i * (seg + 1) + j, b = a + seg + 1; I.push(a, a + 1, b, a + 1, b + 1, b); } };
  if (glass) { const R = hi ? [[.0145, -.040], [.0165, -.052], [.030, -.066], [.050, -.086], [.064, -.108], [.070, -.133], [.0665, -.158], [.055, -.180], [.036, -.196], [.016, -.203], [0, -.2045]] : [[.015, -.042], [.046, -.080], [.069, -.120], [.066, -.160], [.040, -.194], [0, -.204]]; lathe(R, hi ? 22 : 8, 3); }
  else {
    const sg = hi ? 6 : 4; { const o = P.length / 3; for (let i = 0; i < 2; i++) for (let j = 0; j <= sg; j++) { const t = j / sg * TAU; v(cos(t), i, sin(t), cos(t), 0, sin(t), 0); } for (let j = 0; j < sg; j++) { const a = o + j, b = a + sg + 1; I.push(a, a + 1, b, a + 1, b + 1, b); } }
    lathe(hi ? [[0, .012], [.010, .010], [.0115, 0], [.0195, -.003], [.0205, -.012], [.0185, -.014], [.0205, -.020], [.0185, -.026], [.0205, -.032], [.0185, -.038], [.0165, -.046], [0, -.047]] : [[0, .010], [.019, -.002], [.019, -.040], [0, -.044]], hi ? 14 : 6, 1);
    // 光る線：かごのように、上下を行き来する細い線
    const pts = [], n = hi ? 9 : 4; for (let i = 0; i <= n * 2; i++) { const t = (i >> 1) / n * TAU + (i & 1 ? .22 : 0), up = (i + 1 >> 1) & 1; pts.push([cos(t) * (up ? .013 : .022), up ? -.092 : -.156, sin(t) * (up ? .013 : .022)]); } for (let i = 0; i < pts.length - 1; i++) { const a = pts[i], b = pts[i + 1], d = [b[0] - a[0], b[1] - a[1], b[2] - a[2]], l = Math.hypot(...d) || 1, s = hi ? 5 : 3, ux = Math.abs(d[1] / l) > .9 ? [1, 0, 0] : [0, 1, 0]; let p = [d[1] * ux[2] - d[2] * ux[1], d[2] * ux[0] - d[0] * ux[2], d[0] * ux[1] - d[1] * ux[0]]; const pl = Math.hypot(...p) || 1; p = p.map(x => x / pl); const q = [(d[1] * p[2] - d[2] * p[1]) / l, (d[2] * p[0] - d[0] * p[2]) / l, (d[0] * p[1] - d[1] * p[0]) / l], o = P.length / 3; for (const e of [a, b]) for (let j = 0; j <= s; j++) { const t = j / s * TAU, nx = p.map((x, k) => x * cos(t) + q[k] * sin(t)); v(e[0] + nx[0] * .0011, e[1] + nx[1] * .0011, e[2] + nx[2] * .0011, ...nx, 2); } for (let j = 0; j < s; j++) { const g = o + j, h = g + s + 1; I.push(g, h, g + 1, g + 1, h, h + 1); } }
  }
  const g = new THREE.InstancedBufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(P), 3)); g.setAttribute('normal', new THREE.BufferAttribute(new Float32Array(M), 3)); g.setAttribute('aK', new THREE.BufferAttribute(new Float32Array(K), 1)); g.setIndex(I); return g;
}

export class Lamps {
  constructor(M, U, lite) {
    this.lite = lite; this.U = U; this.A = ['iA', 'iB', 'iC'].map(() => { const a = new THREE.InstancedBufferAttribute(new Float32Array(N * 4), 4); a.setUsage(THREE.DynamicDrawUsage); return a; });
    const fin = g => { ['iA', 'iB', 'iC'].forEach((n, i) => g.setAttribute(n, this.A[i])); g.instanceCount = 0; return g; }, hal = new THREE.InstancedBufferGeometry(); hal.setAttribute('position', new THREE.BufferAttribute(new Float32Array([-.5, -.5, 0, .5, -.5, 0, .5, .5, 0, -.5, .5, 0]), 3)); hal.setIndex([0, 1, 2, 0, 2, 3]);
    this.G = { o: [fin(shape(0, 0)), fin(shape(1, 0))], g: [fin(shape(0, 1)), fin(shape(1, 1))], h: fin(hal) }; const mesh = (g, m, ord) => { const q = new THREE.Mesh(g, m); q.frustumCulled = false; q.matrixAutoUpdate = false; q.renderOrder = ord; return q; };
    this.mo = mesh(this.G.o[0], M.lampO, 2); this.mg = mesh(this.G.g[0], M.lampG, 9); this.mh = mesh(this.G.h, M.lampH, 11); this.mg.layers.enable(1); this.mh.layers.enable(1); this.meshes = [this.mo, this.mg, this.mh];
    // 光の地図：電球ごとの光を足しこんでおき、変わった分だけ足し引きする
    this.F32 = new Float32Array(MW * MH * 4); this.H16 = new Uint16Array(MW * MH * 4); const t = this.map = new THREE.DataTexture(this.H16, MW, MH, THREE.RGBAFormat, THREE.HalfFloatType); t.minFilter = t.magFilter = THREE.LinearFilter; t.wrapS = t.wrapT = THREE.ClampToEdgeWrapping; t.generateMipmaps = false; t.needsUpdate = true; U.uLM.value = t; U.uLO.value.set(MX, MZ, 1 / MXW, 1 / MZW);
    // 1つずつの様子。on=明るさ to=めあて sz=コードののびぐあい dl=始まるまでの秒 ag=消えてからの秒 lv=地図に入っている明るさ fly=飛んでいる情報
    this.L = Array.from({ length: N }, (_, i) => ({ i, x: 0, y: 2.6, z: 0, on: 0, to: 0, sz: 0, dl: 0, ag: 99, lv: 0, fl: 0, fly: null, ph: 0 })); this.D = Array.from({ length: ND }, () => ({ x: 0, y: 1.5, z: 0, on: 0, to: 0, lv: 0 }));
    this.n = 0; this.want = 0; this.sot = 0; this.gone = 0; this.home = []; this.fx = []; this.cnt = 0; this.gk = 1; this.dirty = 1; this.show = 0;
  }
  // 灯りの場所。0番（あかり）は手もとの近くまで低く、黒板のすぐ下に見える高さ。つづきは机の上、すき間へと、まん中から外へふえていく。黒板の字の前には下げない
  layout(o, tw, st) {
    const r = rng(23), F = o.F, W = o.WH, b = o.bd, S = o.seats || [], cy = 4.3, cz = 14.5, keep = this.L.map(l => [l.on, l.to, l.sz, l.ag]); this.o = o; this.tw = tw; const zb = o.zb, R = o.lampR, mid = [b.x, -2.9];
    const home = o.home, CM = home ? [[4.6, 14.4], [4.0, 18]] : [[cy, cz], [4.9, 21]], bad = (x, y, z) => CM.some(([Y, Q]) => { const x1 = x * (Q - zb) / (Q - z), p = y + (y - Y) * (zb - z) / (z - Q); return Math.abs(x1 - b.x) < b.w / 2 + .12 && p > b.y - .02 && p < b.y + b.h + .07; });   // よこ長とたて長、2つの目の高さから見て、黒板の字にかからない所
    const P = []; for (let i = 0; i < N; i++) {
      let x, z, low = 0; if (i < S.length && i < 40 && !(home && i)) { const s = S[i]; x = s.x + (i ? (r() - .5) * .30 : 0); z = s.z - .34 + (i ? (r() - .5) * .22 : .12); low = i === 0 ? 1 : r() < .55 ? 1 : 0; } else { let best = -1; const rad = 1.4 + .50 * Math.sqrt(i); for (let k = 0; k < 26; k++) { const q = home && i < 40 ? [-5.8, 1.25, zb + .30, zb + 1.5] : R[(R.length > 1 && i > 70 && r() < .34) ? 1 : 0], u = lerp(q[0], q[1], r()), w = lerp(q[2], q[3], r()); let d = 9; for (const p of P) d = Math.min(d, Math.hypot(p[0] - u, p[2] - w)); d /= 1 + .30 * Math.max(0, Math.hypot(u - mid[0], (w - mid[1]) * 1.2) - rad); if (d > best) { best = d; x = u; z = w; } } }
      let y; const wv = .5 + .5 * sin(x * 1.15 + 1.2) * cos(z * .95 + .4); if (i === 0) { const k = (z - zb) / (cz - z); y = clamp((b.y - .13 + cy * k) / (1 + k), 1.36, 1.80) + .13; } else if (low) y = 2.02 + r() * .26; else y = lerp(W - (W > 4 ? 1.95 : 1.35), W - .52, wv * .45 + r() * .55);
      if (i && bad(x, y - .13, z)) { y = 1.98 + r() * .10; if (!low || bad(x, y - .13, z)) { y = W - .34; for (let k = 0, e = r(); k < 24 && !bad(x, y - .33, z) && e > k * .055; k++) y -= .06; } } P.push([x, y, z]);
    }
    P.forEach((p, i) => { const l = this.L[i]; l.x = p[0]; l.y = p[1]; l.z = p[2]; l.ph = r(); [l.on, l.to, l.sz, l.ag] = keep[i]; l.fly = null; l.fl = 0; l.lv = 0; }); this.D.forEach((d, i) => { const s = S[i]; d.lv = 0; if (s) { d.x = s.x; d.z = s.z - .42; } else if (i === 40 && o.cl) { d.x = o.cl.x - .12; d.z = o.cl.z; } else d.on = d.to = 0; }); this.F32.fill(0); this.H = tw.homes || []; this.home = []; this.homes(st.grad); this.dirty = 1; this.U.uLP.value.x = F; this.U.uLW.value = W; this.F = F; this.W = W;
  }
  // 灯りの数。now=すぐに
  set(st, now) {
    const op = st.flags.open, n = this.want = Math.max(0, Math.min(N, Math.round(st.lamps) - this.sot)); this.n = n; this.akari = st.akari; const base = op ? 0 : Math.max(8, Math.min(26, n || 14)); this.closed = !op; let a = 0, b = 0; const L = this.L; let cur = 0; for (const l of L) if (l.to) cur++; const gl = op ? n : 0, up = Math.max(0, gl - cur), dn = Math.max(0, cur - gl);
    for (let i = 0; i < N; i++) { const l = L[i], w = op && i < n ? 1 : 0; if (l.fly) continue; l.keep = i < base ? 1 : 0; if (now) { l.to = w; l.on = w; l.sz = w || l.keep ? 1 : 0; l.dl = 0; l.ag = 99; l.fl = 0; continue; } if (w && !l.to) { l.to = 1; l.dl = Math.min(1.1, up * .05) * (a++ / Math.max(1, up)); } else if (!w && l.to) l.to = -1; else if (l.keep) l.to = l.to || 0; }
    if (!now && dn) { const T = Math.min(2.6, dn * .16); for (let i = N - 1; i >= 0; i--) { const l = L[i]; if (l.to === -1) { l.to = 0; l.dl = T * (b++ / Math.max(1, dn)); l.ag = 0; } } } this.dirty = 1; return this;
  }
  // 街の窓にともっている灯りの数（いままでに卒業した子）。飛んでいる途中の分は数に入れて、着くのを待つ
  homes(n) { const k = Math.max(0, Math.min(this.H.length, Math.round(n || 0)) - this.L.filter(l => l.fly).length); while (this.home.length > k) this.home.pop(); while (this.home.length < k) this.home.push([...this.H[this.home.length], -99]); }
  desk(i, on) { const d = this.D[i]; if (d) d.to = on ? 1 : 0; }
  // 灯りが n 個、コードをはなれて、開いた窓から夜の街へ出ていく。終わったら知らせる
  out(n, { quiet = 0, calm = false, spread = 0 } = {}) {
    const L = this.L.filter(l => l.on > .3 && !l.fly && l.to).sort((a, b) => b.i - a.i).slice(0, Math.max(0, Math.round(n))); if (!L.length) return Promise.resolve(0); const r = rng(this.gone * 7 + 5), T = spread || clamp(.35 + L.length * .055, .4, 2.3); this.gone += L.length;
    if (calm) { for (const l of L) { l.to = 0; l.on = 0; l.ag = 0; } return Promise.resolve(L.length); }
    return new Promise(ok => { let left = L.length; L.sort(() => r() - .5).forEach((l, k) => { l.fly = { t: -(L.length > 1 ? T * k / L.length : 0), d: 2.35 + r() * .5, ok: () => { if (!--left) ok(L.length); }, quiet, P: null, r: [r(), r(), r(), r()] }; }); });
  }
  // 飛ぶ道：コードの先 → 窓 → 外へ出て、屋根の上をひろがり → 街の家の窓
  _path(l) {
    const f = l.fly, o = this.o, w = o.wn, F = this.F, H = this.H, [a, b, c, d] = f.r, p = [l.x + this._sx(l), F + l.y - .13, l.z + this._sz(l)], wx = lerp(w.x0 + .28, w.x1 - .28, a), wy = F + lerp(w.y0 + .45, w.y1 - .30, b), h = f.h = H.length ? H[(this.home.length + this.L.filter(q => q.fly && q.fly.h).length) % H.length] : [lerp(-26, 30, c), 2.5 + d * 3, -24 - 26 * d, 1, 1.2], sd = Math.sign(h[0] - wx) || 1;
    f.P = [p, [p[0] + (wx - p[0]) * .10, p[1] + .10 + .10 * d, p[2] + .16], [lerp(p[0], wx, .55), lerp(p[1], wy, .55) + .10, lerp(p[2], o.zb + 1.0, .60)], [wx, wy, o.zb], [wx + sd * (.8 + c), wy + 1.3 + d * 1.1, o.zb - 2.4], [lerp(wx, h[0], .42), Math.max(F + 6.4 + 2.6 * d, h[1] + 5), lerp(o.zb, h[2], .45)], [h[0], h[1], h[2]]]; f.K = [0, .13, .30, .44, .54, .76, 1]; f.T = 4.6 + d * .8;
  }
  _sx(l) { const t = this.t || 0, h = l.ph * TAU; return (this.sw || 0) * .016 * (sin(t * .83 + h) + .5 * sin(t * 1.61 + h * 2.3)) * (this.W - l.y); }
  _sz(l) { const t = this.t || 0, h = l.ph * TAU; return (this.sw || 0) * .016 * (cos(t * .71 + h * 1.3) + .5 * sin(t * 1.43 + h * 1.7)) * (this.W - l.y); }
  _at(f, u) { const K = f.K, P = f.P; let i = 0; while (i < K.length - 2 && u > K[i + 1]) i++; const k = clamp((u - K[i]) / (K[i + 1] - K[i])), a = P[Math.max(0, i - 1)], b = P[i], c = P[i + 1], d = P[Math.min(P.length - 1, i + 2)], q = [0, 0, 0]; for (let j = 0; j < 3; j++) q[j] = .5 * (2 * b[j] + (c[j] - a[j]) * k + (2 * a[j] - 5 * b[j] + 4 * c[j] - d[j]) * k * k + (3 * b[j] - a[j] - 3 * c[j] + d[j]) * k * k * k); return q; }
  // 光の地図へ、1つぶんの光の増えた分を足す
  _splat(x, y, z, dv, wide) {
    const F = this.F32, h = Math.max(.35, y - .95), h2 = h * h, cx = (x - MX) / MXW * MW - .5, cz = (z - MZ) / MZW * MH - .5, R = wide, rx = R / MXW * MW, rz = R / MZW * MH, i0 = Math.max(0, Math.ceil(cx - rx)), i1 = Math.min(MW - 1, Math.floor(cx + rx)), j0 = Math.max(0, Math.ceil(cz - rz)), j1 = Math.min(MH - 1, Math.floor(cz + rz)), ax = MXW / MW, az = MZW / MH;
    for (let j = j0; j <= j1; j++) { const dz = (cz - j) * az; for (let i = i0; i <= i1; i++) { const dx = (cx - i) * ax, d2 = dx * dx + dz * dz, e = 1 - d2 / (R * R); if (e <= 0) continue; const q = d2 + h2, d = Math.sqrt(q), I = dv * e * e / (q + .22), k = (j * MW + i) * 4, w = I / d; F[k] += dx * w; F[k + 1] += h * w; F[k + 2] += dz * w; F[k + 3] += I; } }
  }
  // 毎コマ。day=昼のうすさ（0=夜 1=昼）
  tick(t, dt, { still = false, calm = false, day = 0, near = 0, px = .001 } = {}) {
    this.t = t; this.sw = calm ? 0 : 1; const U = this.U, [IA, IB, IC] = this.A.map(a => a.array), F = this.F, W = this.W, L = this.L, kd = still ? 9 : dt; let c = 0, m = 0, ch = this.dirty; this.fx.length = 0; this.dirty = 0; this.nf = L.reduce((a, l) => a + (l.fly && l.fly.t > 0 ? 1 : 0), 0); let sum = 0, moving = 0;
    for (const l of L) {
      if (l.fly) {
        const f = l.fly, was = f.t; f.t += dt; if (f.t < 0) { l.on += (1 - l.on) * .2; } else { if (!f.P) { this._path(l); } const u = f.t / f.T, e = u < .5 ? 1.55 * u * u + .30 * u : (() => { const q = u; return .5375 + (q - .5) * 1.42 - (q - .5) * (q - .5) * .99; })(); if (u >= .60 && f.ok) { f.ok(); f.ok = null; } if (u >= 1) { f.ok?.(); if (this.home.length < 90) this.home.push([...f.h, t]); l.fly = null; l.on = l.to = 0; l.sz = 0; l.fl = 0; l.ag = 99; ch = 1; if (l.i < this.n) l.to = 0; continue; } f.q = this._at(f, clamp(e)); f.u = u; l.fl = Math.min(1, f.t / .25); l.on = 1 + .35 * Math.sin(Math.min(1, u * 2.4) * Math.PI); moving = 1; void was; if (!this.lite) { const K = clamp(Math.floor(300 / Math.max(1, this.nf || 1)), 3, 9), big = 1 + 1.5 * smooth(.36, .80, u), en = smooth(1, .86, u); this.fx.push([...f.q, 1.05 * big, .34 * l.fl * (.4 + .6 * smooth(.36, .7, u)), l.i === 0], [...f.q, .42 * big, .75 * l.fl, l.i === 0]); for (let k = 1; k <= K; k++) { const v = e - k * .0135 * (5 + K) / 14, c = 1 - k / (K + 1); if (v > .015) this.fx.push([...this._at(f, v), (.07 + .24 * c) * big, .62 * c ** 1.5 * en, l.i === 0]); } } }
      } else {
        if (l.dl > 0) { l.dl -= kd; } else if (l.to) { l.sz = Math.min(1, l.sz + kd / .55); if (l.sz > .72) { const g = 1 - Math.exp(-kd * 9); l.on += (1 - l.on) * g; if (!still && l.on < .7 && Math.sin(t * 61 + l.i * 7) > .55) l.on *= .55; } l.ag = 0; } else {
          if (l.on > 0) { l.ag += kd; const a = l.ag; l.on = still ? 0 : a < .10 ? 1 + a * 3.2 : Math.max(0, 1.32 - (a - .10) * 5.2); if (l.on <= 0) { l.on = 0; l.ag = 0; } } else { l.ag += kd; if (!l.keep && (l.ag > 7.5 || still && l.ag > 2)) l.sz = Math.max(0, l.sz - kd / .9); else if (l.keep) l.sz = Math.min(1, l.sz + kd / .6); }
        }
      }
      const on = l.fly && l.fly.t > 0 ? Math.max(0, l.on * (1 - l.fly.t / .8)) : l.on; sum += Math.min(1, on); if (Math.abs(on - l.lv) > .003 || ch && l.lv !== on) { if (l.i > 3) this._splat(l.x, l.y - .13, l.z, on - l.lv, 5.2); l.lv = on; m = 1; }
      const h = U.uHL.value[l.i]; if (h) { const p = l.fly && l.fly.q ? l.fly.q : [l.x + this._sx(l), F + l.y - .13, l.z + this._sz(l)]; h.set(p[0], p[1], p[2], l.fly ? l.on * smooth(.5, .2, l.fly.u || 0) : l.on); }
      if (l.sz > .004 || l.fly) { const k = c++ * 4, e = smooth(0, 1, l.sz), full = W - l.y; IA[k] = l.x; IA[k + 1] = F + W; IA[k + 2] = l.z; IA[k + 3] = lerp(.05, full, e) * (l.sz < 1 && l.to ? 1 + .06 * sin(l.sz * 9) : 1); IB[k] = l.on; IB[k + 1] = this.size * (l.fly ? 1 + 1.1 * smooth(.40, .80, l.fly.u || 0) : .35 + .65 * e) * (l.i === 0 && this.akari ? 1.08 : 1); IB[k + 2] = l.ph; IB[k + 3] = l.i === 0 && this.akari ? 1 : 0; const q = l.fly && l.fly.q; if (q) { IC[k] = q[0]; IC[k + 1] = q[1]; IC[k + 2] = q[2]; IC[k + 3] = l.fl; } else IC[k + 3] = 0; }
    }
    for (const d of this.D) { if (d.on !== d.to) { d.on = still ? d.to : clamp(d.on + clamp(d.to - d.on, -dt * 2.2, dt * 2.2)); } if (Math.abs(d.on - d.lv) > .02 || d.lv !== d.on && d.on === d.to) { this._splat(d.x, d === this.D[40] ? 1.75 : 1.42, d.z, (d.on - d.lv) * (d === this.D[40] ? .62 : .30), d === this.D[40] ? 2.3 : 1.5); d.lv = d.on; m = 1; } }
    this.cnt = c; this.sum = sum; this.moving = moving; const nn = Math.max(1, sum), ks = still ? 1 : 1 - Math.exp(-dt * 3), to = [G(nn), (.80 + .62 / (1 + nn / 14)) * (near ? 1 : 1.42), 1 / (1 + nn / 26)]; this.g3 ||= [...to]; if (still || !this.size) this.g3 = [...to]; else for (let i = 0; i < 3; i++) this.g3[i] += (to[i] - this.g3[i]) * ks; const [g, s, w] = this.g3; this.size = s; for (const a of this.A) { a.clearUpdateRanges(); a.addUpdateRange(0, Math.max(4, c * 4)); a.needsUpdate = true; } for (const q of [...this.G.o, ...this.G.g, this.G.h]) q.instanceCount = c; for (const q of this.meshes) q.visible = c > 0; const hi = near || nn <= 12 ? 1 : 0; this.mo.geometry = this.G.o[hi]; this.mg.geometry = this.G.g[hi];
    // 灯りが1か所に集まりすぎた所（自宅の教室など）は、ゆるやかに頭打ちにする。人の顔が白くとばないように（ふつうの教室では、ほとんど変わらない）
    if (m) { const f = this.F32, h = this.H16, th = THREE.DataUtils.toHalfFloat, gk = G(nn), [lo, wd] = this.o.home ? [.65, .70] : [1.5, .8]; for (let i = 0; i < f.length; i += 4) { const s = f[i + 3] * gk, e = s - lo, k = e > 0 ? (lo + e / (1 + e / wd)) / s : 1; for (let j = 0; j < 4; j++) h[i + j] = th(Math.min(60, f[i + j] * k)); } this.map.needsUpdate = true; }
    const nd = 1 - .72 * day; U.uLC.value.set(1.0, .60, .265).multiplyScalar(g * nd); U.uLG.value.set(lerp(1.35, 2.7, w) * (1 - .35 * day), lerp(.20, 1.05, w) * nd, lerp(.36, 1.05, w * w), 1); for (let i = 0; i < 4; i++) { const h = U.uHL.value[i]; h.w *= g * lerp(.75, 1.75, w * w) * nd; U.uHC.value[i].set(1, .60, .265); if (i === 0 && this.akari) U.uHC.value[0].set(1, .50, .165); } U.uLP.value.z = px; U.uLP.value.w = calm ? .0 : 1;
    this.solo = smooth(3.4, 1.9, sum) * (sum > .05 ? 1 : 0);
  }
  dispose() { for (const g of [...this.G.o, ...this.G.g, this.G.h]) g.dispose(); this.map.dispose(); }
}
