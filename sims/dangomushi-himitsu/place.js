// 好きな場所の実験：1匹ずつの決まりごとだけで動かす（集まる場所は、はじめから決めていない）
// 決まり：居心地がよい所では「止まりやすく・長く休み・ゆっくり歩く」。居心地が悪くなる向きへ出そうになったら、引き返しやすい。かべに当たったら、かべぞいに歩く
// しめり気の強さ WET は、公開論文の実験（しめった側に約415秒・かわいた側に約185秒＝約69%）に近くなるように合わせた。明るさの強さ DARK は設定（めやす）
export const WET = .075, DARK = .02;
const cl = (x, a, b) => Math.max(a, Math.min(b, x));
export class PlaceSim {
  constructor(n = 40, X = 7, Z = 4.4, rnd = Math.random) { this.n = n; this.X = X; this.Z = Z; this.r = rnd; this.L = { wet: 1, dark: 0 }; this.R = { wet: 0, dark: 0 }; this.reset(); }
  reset() { const r = this.r; this.t = 0; this.hist = []; this.b = Array.from({ length: this.n }, () => ({ x: (r() - .5) * 1.8, z: (r() - .5) * this.Z * 1.5, yaw: r() * 6.283, rest: 0, ph: r() * 6, go: 1, turn: 0, w: r() * 9, s: .85 + r() * .22 })); }
  comfort(x) { const q = x < 0 ? this.L : this.R; return .5 + (q.wet ? 1 : -1) * WET + (q.dark ? 1 : -1) * DARK; }
  step(dt) {
    const r = this.r, { X, Z, b } = this; this.t += dt;
    for (const m of b) {
      const c = this.comfort(m.x);
      if (m.rest > 0) { m.rest -= dt; m.go += (0 - m.go) * Math.min(1, dt * 8); if (m.rest <= 0) m.turn = (r() - .5) * 2.4; continue; }
      if (r() < dt * (.06 + .85 * c * c)) { m.rest = (.8 + 9 * c * c) * (.5 + r()); continue; }
      m.go += (1 - m.go) * Math.min(1, dt * 6); const v = 1.75 * (1.25 - .5 * c) * m.go; m.w += dt; m.turn += (r() - .5) * dt * 9; m.turn *= 1 - dt * 1.6; m.yaw += m.turn * dt;
      let nx = m.x + Math.cos(m.yaw) * v * dt, nz = m.z - Math.sin(m.yaw) * v * dt;
      if ((nx < 0) !== (m.x < 0)) { const dc = c - this.comfort(nx); if (dc > 0 && r() < dc * 1.35) { m.yaw = Math.PI - m.yaw + (r() - .5) * .8; nx = m.x; } }
      const ex = X - .5, ez = Z - .4; if (Math.abs(nx) > ex) { nx = cl(nx, -ex, ex); const up = Math.sin(m.yaw) > 0 ? 1 : -1; m.yaw = up * Math.PI / 2 + (nx > 0 ? 1 : -1) * up * .12; m.turn = 0; } if (Math.abs(nz) > ez) { nz = cl(nz, -ez, ez); const f = Math.cos(m.yaw) > 0; m.yaw = (f ? 0 : Math.PI) + (nz > 0 ? 1 : -1) * (f ? 1 : -1) * .12; m.turn = 0; }
      m.x = nx; m.z = nz; m.ph += v * dt * 24;
    }
    for (let i = 0; i < b.length; i++) for (let j = i + 1; j < b.length; j++) { const p = b[i], q = b[j], dx = q.x - p.x, dz = q.z - p.z, d = Math.hypot(dx, dz) || 1e-3; if (d < .62) { const k = (.62 - d) * .5 * Math.min(1, dt * 8), a = p.rest > 0 ? .15 : 1, e = q.rest > 0 ? .15 : 1; const mv = (o, s) => { const x = cl(o.x + dx / d * s, -X + .5, X - .5); if ((x < 0) === (o.x < 0)) o.x = x; o.z = cl(o.z + dz / d * s, -Z + .4, Z - .4); }; mv(p, -k * a); mv(q, k * e); } }
    this.acc = (this.acc || 0) + dt; if (this.acc > .25) { this.acc = 0; this.hist.push(this.left()); if (this.hist.length > 80) this.hist.shift(); }
  }
  left() { let c = 0; for (const m of this.b) if (m.x < 0) c++; return c; }
  mean() { return this.hist.length ? this.hist.reduce((a, b) => a + b, 0) / this.hist.length / this.n : .5; }
}
