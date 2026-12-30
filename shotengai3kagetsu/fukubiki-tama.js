// 福引の玉の計算（自作・120Hz）：まわる八角の箱・真ちゅうの口・受け皿・机。玉どうしは本当にぶつかる（くりかえしの力積＋まさつ＋回転）。止まったら眠る。
// 長さの1＝箱のまん中から、内がわの板まで（本物なら13cmくらい）。箱の軸は z（手前）。y=0 が机の上。
const { sin, cos, abs, max, min, sqrt, hypot, sign, floor, PI } = Math;
export const D = {
  R: .122, A: 1, ZH: .335, HY: 2.02, AX: .07,           // 玉の半径・箱の内のり・奥行きの半分・軸の高さ・軸の太さ
  SP: 1.275,                                             // 口（真ちゅうの管）の先まで
  TX: .80, T0: -.56, T1: 1.06, TW: .075,                 // 受け皿の内がわ：横・奥・手前・ふちの太さ
  F0: .20, F1: .075, H0: .40, H1: .195,                  // 底の高さ（奥・手前）と、ふちの高さ（奥・手前）
  SX: .985, SW: .15, SH: .105, SZ: .76,                  // 台の足（左右のそり）：横の場所・はば・高さ・長さの半分
  TWX: 5.2, TZ0: -1.7                                    // 机：横の半分・奥のへり
};
export const NASHI = 0, IN = 1, NODO = 2, SOTO = 3, MICHI = 4, RETSU = 5;   // ない／箱の中／口の中／外でころがる／道にそって動く／列にならんだ
const { R, A, ZH, HY, AX, SP, TX, T0, T1, TW, F0, F1, H0, H1, SX, SW, SH, SZ, TWX, TZ0 } = D, D2 = 4 * R * R, SL = (F0 - F1) / (T1 - T0), SN = 1 / hypot(1, SL), GI = 36, GO = 21, NC = 900, TAU = PI * 2;
export const yuka = z => F1 + (T1 - z) * SL;   // 受け皿の底の高さ
const huchi = z => H1 + (H0 - H1) * max(0, min(1, (T1 - z) / (T1 - T0)));
// 向き（四元数）に、回る速さ w を dt だけかける
export function spin(q, i, x, y, z, dt) { const l = hypot(x, y, z); if (l < 1e-6) return; const a = l * dt * .5, s = sin(a) / l, c = cos(a); x *= s; y *= s; z *= s; const X = q[i], Y = q[i + 1], Z = q[i + 2], W = q[i + 3], u = c * X + x * W + y * Z - z * Y, v = c * Y + y * W + z * X - x * Z, t = c * Z + z * W + x * Y - y * X, k = c * W - x * X - y * Y - z * Z, n = 1 / hypot(u, v, t, k); q[i] = u * n; q[i + 1] = v * n; q[i + 2] = t * n; q[i + 3] = k * n; }
export class Tama {
  constructor(n, rnd) {
    const F = k => new Float64Array(n * k); this.n = n; this.rnd = rnd; this.p = F(3); this.v = F(3); this.w = F(3); this.q = F(4); this.m = new Uint8Array(n); this.ty = new Uint8Array(n); this.sl = new Float32Array(n); this.g = new Uint8Array(n);
    const c = k => new Float64Array(NC * k); this.ca = new Int16Array(NC); this.cb = new Int16Array(NC); this.cn = c(3); this.cu = c(3); this.ce = c(1); this.cm = c(1); this.cj = c(1); this.ct = c(3); this.nc = 0; this.ck = new Int32Array(NC); this.cw = new Float64Array(8192); this.cs = new Int32Array(8192).fill(-9); this.no = 0; this.hit = []; this.ZF = 2; this.waku = 0; this.oto = 0; this.X = 0; this.kin = 1; this.nin = 0;
    for (let i = 0; i < n; i++) { let a = rnd() * 2 - 1, b = rnd() * 2 - 1, d = rnd() * 2 - 1, e = rnd() * 2 - 1, l = 1 / (hypot(a, b, d, e) || 1); this.q.set([a * l, b * l, d * l, e * l], i * 4); }
  }
  // 箱の中に、ばらばらに入れる
  ire(i) { const r = this.rnd, a = r() * TAU, d = sqrt(r()) * .72, j = i * 3; this.p[j] = cos(a) * d; this.p[j + 1] = HY + sin(a) * d; this.p[j + 2] = (r() * 2 - 1) * (ZH - R); this.v[j] = this.v[j + 1] = this.v[j + 2] = 0; this.m[i] = IN; this.sl[i] = 0; this.kin = 1; this.g[i] = 0; }
  okosu(i) { this.sl[i] = 0; }
  // a=玉 b=もう1つの玉（なければ -1）。n は a を押しもどす向き、u は相手の面の速さ、e はねかえり、mu まさつ
  _c(a, b, x, y, z, ux, uy, uz, e, mu, kd, key) {
    if (this.nc >= NC) return; const k = this.nc++, k3 = k * 3, v = this.v, i = a * 3; this.ca[k] = a; this.cb[k] = b; this.cn[k3] = x; this.cn[k3 + 1] = y; this.cn[k3 + 2] = z; this.cu[k3] = ux; this.cu[k3 + 1] = uy; this.cu[k3 + 2] = uz; let dx = v[i] - ux, dy = v[i + 1] - uy, dz = v[i + 2] - uz; if (b >= 0) { const j = b * 3; dx = v[i] - v[j]; dy = v[i + 1] - v[j + 1]; dz = v[i + 2] - v[j + 2]; }
    const vn = dx * x + dy * y + dz * z; this.ce[k] = vn < -.55 ? -e * vn : 0; this.cm[k] = mu; this.ck[k] = key; this.cj[k] = vn < -.55 || this.cs[key] !== this.no - 1 ? 0 : this.cw[key] * .92; this.ct[k3] = this.ct[k3 + 1] = this.ct[k3 + 2] = 0; if (vn < -.7 && kd) this.hit.push(kd, -vn, a);
  }
  _solve(it) {
    const { ca, cb, cn, cu, ce, cm, cj, ct, ck, cw, cs, v, w, nc, no } = this, ir = 1 / (.4 * R);
    for (let k = 0; k < nc; k++) { const f = cj[k]; if (f <= 0) continue; const a = ca[k] * 3, b = cb[k] * 3, k3 = k * 3; v[a] += cn[k3] * f; v[a + 1] += cn[k3 + 1] * f; v[a + 2] += cn[k3 + 2] * f; if (b >= 0) { v[b] -= cn[k3] * f; v[b + 1] -= cn[k3 + 1] * f; v[b + 2] -= cn[k3 + 2] * f; } }
    for (let q = 0; q < it; q++) for (let kk = 0; kk < nc; kk++) {
      const k = q & 1 ? kk : nc - 1 - kk, a = ca[k] * 3, b = cb[k] * 3, k3 = k * 3, x = cn[k3], y = cn[k3 + 1], z = cn[k3 + 2], pr = b >= 0; let dx = v[a], dy = v[a + 1], dz = v[a + 2], sx = w[a], sy = w[a + 1], sz = w[a + 2]; if (pr) { dx -= v[b]; dy -= v[b + 1]; dz -= v[b + 2]; sx += w[b]; sy += w[b + 1]; sz += w[b + 2]; } else { dx -= cu[k3]; dy -= cu[k3 + 1]; dz -= cu[k3 + 2]; }
      let f = (ce[k] - (dx * x + dy * y + dz * z)) * (pr ? .5 : 1), o = cj[k], n = max(0, o + f); f = n - o; cj[k] = n; let jx = x * f, jy = y * f, jz = z * f;
      // ふれている所の、横すべり：v − n(n·v) − R(w×n)
      const vn = dx * x + dy * y + dz * z; let tx = dx - x * vn - R * (sy * z - sz * y), ty = dy - y * vn - R * (sz * x - sx * z), tz = dz - z * vn - R * (sx * y - sy * x); const s = pr ? -1 / 7 : -1 / 3.5, ox = ct[k3], oy = ct[k3 + 1], oz = ct[k3 + 2]; let nx = ox + tx * s, ny = oy + ty * s, nz = oz + tz * s; const l = hypot(nx, ny, nz), M = cm[k] * n; if (l > M) { const h = l > 0 ? M / l : 0; nx *= h; ny *= h; nz *= h; } ct[k3] = nx; ct[k3 + 1] = ny; ct[k3 + 2] = nz; tx = nx - ox; ty = ny - oy; tz = nz - oz; jx += tx; jy += ty; jz += tz;
      v[a] += jx; v[a + 1] += jy; v[a + 2] += jz; const rx = -(y * tz - z * ty) * ir, ry = -(z * tx - x * tz) * ir, rz = -(x * ty - y * tx) * ir; w[a] += rx; w[a + 1] += ry; w[a + 2] += rz; if (pr) { v[b] -= jx; v[b + 1] -= jy; v[b + 2] -= jz; w[b] += rx; w[b + 1] += ry; w[b + 2] += rz; }
    }
    for (let k = 0; k < nc; k++) { cw[ck[k]] = cj[k]; cs[ck[k]] = no; }
  }
  // ---- 箱の中。th=箱の角度 om=回る速さ（左回りが＋）
  naka(h, th, om) {
    this.no++;
    const { p, v, w, q, m, n } = this, L = this.LI || (this.LI = new Int16Array(n)); let k = 0, X = 0; for (let i = 0; i < n; i++) if (m[i] === IN) { L[k++] = i; X += p[i * 3]; } this.nin = k; this.X = X; if (!k) return; if (abs(om) > .03) { this.kin = 1; this.shizu = 0; } if (!this.kin) return; for (let a = 1; a < k; a++) { const i = L[a], y = p[i * 3 + 1]; let b = a - 1; while (b >= 0 && p[L[b] * 3 + 1] > y) { L[b + 1] = L[b]; b--; } L[b + 1] = i; }
    const C = this.C8 || (this.C8 = new Float64Array(16)); for (let a = 0; a < 8; a++) { C[a * 2] = cos(th + a * PI / 4); C[a * 2 + 1] = sin(th + a * PI / 4); } this.nc = 0; const sz = this.shizu = (this.shizu || 0) + h, af = 1 - min(.12, .25 * h + max(0, sz - .35) * .05), wf = af - .7 * h;
    for (let a = 0; a < k; a++) { const i = L[a] * 3; v[i + 1] -= GI * h; v[i] *= af; v[i + 1] *= af; v[i + 2] *= af; w[i] *= wf; w[i + 1] *= wf; w[i + 2] *= wf; }
    for (let a = 0; a < k; a++) {
      const I = L[a], i = I * 3, x = p[i], y = p[i + 1] - HY, z = p[i + 2]; for (let s = 0; s < 8; s++) { const c = C[s * 2], d = C[s * 2 + 1]; if (x * c + y * d + R - A > -.003) { const cx = x + c * R, cy = y + d * R; this._c(I, -1, -c, -d, 0, -om * cy, om * cx, 0, .34, .42, 1, 4096 + s * 64 + I); } }
      if (abs(z) + R - ZH > -.002) { const g = z > 0 ? 1 : -1; this._c(I, -1, 0, 0, -g, -om * y, om * x, 0, .3, .07, 0, 4608 + (g > 0 ? 64 : 0) + I); } const r = hypot(x, y); if (r < AX + R + .002 && r > 1e-4) this._c(I, -1, x / r, y / r, 0, 0, 0, 0, .4, .2, 1, 4736 + I);
      for (let b = a + 1; b < k; b++) { const J = L[b], j = J * 3, dx = x - p[j], ey = y + HY - p[j + 1], dz = z - p[j + 2], d2 = dx * dx + ey * ey + dz * dz; if (d2 < D2 * 1.03 && d2 > 1e-9) { const l = 1 / sqrt(d2); this._c(I, J, dx * l, ey * l, dz * l, 0, 0, 0, .42, .16, 2, I < J ? I * 64 + J : J * 64 + I); } }
    }
    this._solve(9); let e = 0; for (let a = 0; a < k; a++) { const i = L[a] * 3, s = v[i] * v[i] + v[i + 1] * v[i + 1] + v[i + 2] * v[i + 2]; if (s > e) e = s; p[i] += v[i] * h; p[i + 1] += v[i + 1] * h; p[i + 2] += v[i + 2] * h; spin(q, L[a] * 4, w[i], w[i + 1], w[i + 2], h); }
    this._push(L, k, C); this.oto = max(this.oto * .93, min(1, sqrt(e) / 6)); if (e < .012 + max(0, sz - 2.2) * .007 && abs(om) < .02) { if ((this.waku += h) > .4) { this.kin = 0; for (let a = 0; a < k; a++) { const i = L[a] * 3; v[i] = v[i + 1] = v[i + 2] = w[i] = w[i + 1] = w[i + 2] = 0; } } } else this.waku = 0;
  }
  // めりこみを直す（速さは変えない）
  _push(L, k, C) {
    const { p } = this; for (let t = 0; t < 3; t++) {
      for (let a = 0; a < k; a++) { const i = L[a] * 3; for (let b = a + 1; b < k; b++) { const j = L[b] * 3, dx = p[i] - p[j], dy = p[i + 1] - p[j + 1], dz = p[i + 2] - p[j + 2], d2 = dx * dx + dy * dy + dz * dz; if (d2 < D2 && d2 > 1e-9) { const l = sqrt(d2), f = (2 * R - l) * .42 / l; p[i] += dx * f; p[i + 1] += dy * f; p[i + 2] += dz * f; p[j] -= dx * f; p[j + 1] -= dy * f; p[j + 2] -= dz * f; } } }
      if (C) for (let a = 0; a < k; a++) { const i = L[a] * 3; for (let s = 0; s < 8; s++) { const c = C[s * 2], d = C[s * 2 + 1], o = p[i] * c + (p[i + 1] - HY) * d + R - A; if (o > 0) { p[i] -= c * o; p[i + 1] -= d * o; } } const z = p[i + 2], m = ZH - R; if (z > m) p[i + 2] = m; else if (z < -m) p[i + 2] = -m; }
      else for (let a = 0; a < k; a++) this._yuka(L[a], 1);
    }
  }
  // 外の形とのふれあい。fix=1 なら、めりこみを直すだけ
  _yuka(I, fix) {
    const { p } = this, i = I * 3, x = p[i], y = p[i + 1], z = p[i + 2]; let nk = 0; const c = (nx, ny, nz, o, e, mu, kd) => { if (fix) { if (o > 0) { p[i] += nx * o; p[i + 1] += ny * o; p[i + 2] += nz * o; } } else this._c(I, -1, nx, ny, nz, 0, 0, 0, e, mu, kd, 5120 + nk++ * 64 + I); };
    const nx = abs(x) < TX, nz = z > T0 && z < T1; if (nx && nz && y < 1) { const o = R - (y - yuka(z)) * SN; if (o > -.002) { c(0, SN, SL * SN, o, .40, .55, 3); this.g[I] = 1; } } else if (abs(x) < TWX && z > TZ0 && z < this.ZF && y > -.3) { const o = R - y; if (o > -.002 && o < .3) { c(0, 1, 0, o, .48, .45, 4); this.g[I] = 2; } }
    // 受け皿のふち（上が丸い板）と、台のそり
    const kabe = (px, pz, ht, w, kd) => { const py = min(y, ht - w), dx = x - px, dy = y - py, dz = z - pz, d2 = dx * dx + dy * dy + dz * dz, s = R + w; if (d2 < s * s * 1.02 && d2 > 1e-9) { const l = sqrt(d2); c(dx / l, dy / l, dz / l, s - l, .42, .25, kd); } }, hw = TW / 2, tx = TX + hw, cz = max(T0 - hw, min(T1 + hw, z)), cx = max(-tx, min(tx, x));
    if (y < H0 + R + .01 && abs(x) < TX + .4 && z < T1 + .4 && z > T0 - .4) { if (abs(abs(x) - tx) < R + hw + .02) kabe(sign(x) * tx, cz, huchi(cz), hw, 3); if (abs(z - T1 - hw) < R + hw + .02) kabe(cx, T1 + hw, H1, hw, 3); if (abs(z - T0 + hw) < R + hw + .02) kabe(cx, T0 - hw, H0, hw, 3); }
    if (y < SH + R + .01 && abs(abs(x) - SX) < SW / 2 + R + .02) kabe(sign(x) * SX, max(-SZ, min(SZ, z)), SH, SW / 2, 4);
  }
  // ---- 外（受け皿・机の上）
  soto(h) {   // naka のあとに、同じこまで呼ぶ（こまの番号 no は naka が進める）
    const { p, v, w, q, m, n, sl } = this, L = this.LO || (this.LO = new Int16Array(n)), S = this.LS || (this.LS = new Int16Array(n)); let k = 0, s = 0; for (let i = 0; i < n; i++) if (m[i] === SOTO) { if (sl[i] >= .3) S[s++] = i; else L[k++] = i; } this.nso = k; if (!k) return; this.nc = 0;
    for (let a = 0; a < k; a++) { const i = L[a] * 3; v[i + 1] -= GO * h; w[i] *= 1 - .5 * h; w[i + 1] *= 1 - 3 * h; w[i + 2] *= 1 - .5 * h; this.g[L[a]] = 0; }
    for (let a = 0; a < k; a++) {
      const I = L[a], i = I * 3; this._yuka(I, 0); const x = p[i], y = p[i + 1], z = p[i + 2]; for (let b = a + 1; b < k; b++) { const J = L[b], j = J * 3, dx = x - p[j], dy = y - p[j + 1], dz = z - p[j + 2], d2 = dx * dx + dy * dy + dz * dz; if (d2 < D2 * 1.03 && d2 > 1e-9) { const l = 1 / sqrt(d2); this._c(I, J, dx * l, dy * l, dz * l, 0, 0, 0, .5, .14, 2, I < J ? I * 64 + J : J * 64 + I); } }
      for (let b = 0; b < s; b++) { const J = S[b], j = J * 3, dx = x - p[j], dy = y - p[j + 1], dz = z - p[j + 2], d2 = dx * dx + dy * dy + dz * dz; if (d2 < D2 * 1.03 && d2 > 1e-9) { const l = 1 / sqrt(d2), vn = (v[i] * dx + v[i + 1] * dy + v[i + 2] * dz) * l; if (vn < -.16) sl[J] = 0; this._c(I, -1, dx * l, dy * l, dz * l, 0, 0, 0, .3, .2, 2, I < J ? I * 64 + J : J * 64 + I); } }
    }
    this._solve(8); for (let a = 0; a < k; a++) {
      const I = L[a], i = I * 3; if (this.g[I]) { const c = hypot(v[i], v[i + 2]), f = c > 0 ? max(0, 1 - (this.g[I] === 1 ? .030 : .042) * GO * h / c) : 1; v[i] *= f; v[i + 2] *= f; w[i] *= f; w[i + 2] *= f; w[i + 1] *= 1 - 6 * h; }
      p[i] += v[i] * h; p[i + 1] += v[i + 1] * h; p[i + 2] += v[i + 2] * h; spin(q, I * 4, w[i], w[i + 1], w[i + 2], h); const e = v[i] * v[i] + v[i + 1] * v[i + 1] + v[i + 2] * v[i + 2]; if (p[i + 1] < -3.2) { sl[I] = 9; v[i] = v[i + 1] = v[i + 2] = 0; continue; } if (e < .012 && (this.g[I] || e < .002)) { if ((sl[I] += h) >= .3) { v[i] = v[i + 1] = v[i + 2] = w[i] = w[i + 1] = w[i + 2] = 0; } } else sl[I] = 0;
    }
    this._push(L, k, null); // 眠っている玉へのめりこみ
    for (let a = 0; a < k; a++) { const i = L[a] * 3; for (let b = 0; b < s; b++) { const j = S[b] * 3, dx = p[i] - p[j], dy = p[i + 1] - p[j + 1], dz = p[i + 2] - p[j + 2], d2 = dx * dx + dy * dy + dz * dz; if (d2 < D2 && d2 > 1e-9) { const l = sqrt(d2), f = (2 * R - l) * .8 / l; p[i] += dx * f; p[i + 1] += dy * f; p[i + 2] += dz * f; } } }
  }
  // 口に、いちばん近い玉（箱の中）
  chikai(mx, my, lim, k = 0, sp = 0) {
    const L = this.L9 ||= []; L.length = 0; let b = -1, d = lim * lim; for (let i = 0; i < this.n; i++) if (this.m[i] === IN && (k === 0 || (this.ty[i] === 6) === (k > 0))) { const j = i * 3, x = this.p[j] - mx, y = this.p[j + 1] - my, z = this.p[j + 2], e = x * x + y * y + z * z * .7; if (e < d) { d = e; b = i; } if (sp && e < lim * lim) L.push(i, e); }
    // sp：いちばん近い玉から、この長さまで遠い玉も、くじに入れる
    if (sp && b >= 0) { const m = Math.min(lim, sqrt(d) + sp) ** 2; let c = 0; for (let q = 0; q < L.length; q += 2) if (L[q + 1] <= m && this.rnd() * ++c < 1) b = L[q]; } return b;
  }
  get awake() { return this.kin && this.nin > 0 || this.nso > 0; }
}
