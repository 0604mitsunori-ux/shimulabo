// 総会の3D：席の人の動き。1人ずつ、あげる手・首・体・うで組み・うとうと・ひそひそ・拍手を、ばねでなめらかに動かす
import { clamp, lerp, rng } from './hito3d-geo.js';
import { DESK, MEZ, WB } from './shukai3d-room.js';
const { sin, cos, PI, abs, max, min, atan2, hypot, round } = Math, TAU = PI * 2, wrap = a => { while (a > PI) a -= TAU; while (a < -PI) a += TAU; return a; };
// 8列×5段。まん中に通路
export const COLX = [-2.42, -1.80, -1.18, -.56, .86, 1.48, 2.10, 2.72], ROWZ = [-.62, .36, 1.34, 2.32, 3.30], ISU = { x: .16, z: 4.40 };
const SLOT = (() => { const L = []; for (let r = 4; r >= 0; r--) for (const c of [3, 4, 2, 5, 1, 6, 0, 7]) L.push([c, r]); return L; })();   // うしろの席から、うまっていく
const PR = { tw: [16, 7.5], te: [17, 7.6], yaw: [34, 10.5], mi: [22, 8.6], nemu: [6, 5], clap: [40, 12], ude: [12, 7], hiso: [18, 8], ma: [14, 7], sag: [12, 7], odo: [150, 17] }, KS = Object.keys(PR);
export class Seki {
  constructor() { this.L = []; this.chair = []; this.t = 0; this.cnt = 0; this.mode = ''; this.mood = 'hi'; this.r = rng(9); }
  // 席の人を並べる。返す値＝いす（x, z, 向き, 色）
  set(seats, me) {
    const n = seats.length, old = this.L, L = this.L = []; this.me = null; const C = this.chair = [];
    for (let i = 0; i < 40; i++) { const [c, r] = SLOT[i], q = rng(i * 17 + 3), x = COLX[c] + (q() - .5) * .05, z = ROWZ[r] + (q() - .5) * .06, ry = PI + (q() - .5) * .13 + (x - .16) * .035, s = seats[i], ch = { x, z, ry, i, c, r, tilt: 0, y: 0, col: q(), seat: s || null }; C.push(ch); if (s) L.push(this._p(s, i, ch, me)); }
    this.by = new Map(L.map(p => [p.id, p])); this.here = L.filter(p => p.here); this.cnt = 0; void old; void n; this.nap = this.here.filter(p => p.age > 66).sort((a, b) => a.z1 - b.z1).slice(0, 2); if (!this.nap.length && this.here.length > 6) this.nap = [this.here[3]]; for (const p of this.here) p.idle(this);
  }
  _p(s, i, ch, me) { const q = rng((+s.id || i) * 131 + 11 + i), p = new P(); Object.assign(p, { id: s.id, k: s.k, here: s.here, isMe: s.me, spec: s.me ? { who: me } : { who: s.who, k: s.k }, age: +s.who.age || 60, ok: s.ok, ch, x: ch.x, z: ch.z, ry: ch.ry, i, r: q, z1: q() }); return p; }
  add(o) { const p = new P(); Object.assign(p, { r: rng(7), z1: .5, here: true, i: 90, ok: 0, age: 40, ...o }); return p; }
  tick(dt) { this.t += dt; const all = this.here; for (const p of all) p.step(dt, this); for (const p of this.ex || []) p.step(dt, this); }
  snap() { for (const p of [...this.here, ...(this.ex || [])]) { p.step(0, this); for (const k of KS) { p.a[k] = p.T(k, this); p.v[k] = 0; } } }
  // となりの人（左右）
  nei(p, d) { return this.here.find(q => q !== p && q.ch.r === p.ch?.r && abs(q.x - p.x - d * .62) < .25) || null; }
  // だれかの方を見る：首（yaw）と、体（mi）に分ける
  static to(p, x, z, k = 1) { const a = wrap(atan2(x - p.x, z - p.z) - p.ry), s = Math.sign(a), m = abs(a); return { yaw: s * min(1.42, m * .60) * k, mi: s * clamp((m - .45) * .80, 0, 1.45) * k, tw: s * clamp((m - 1.3) * .28, 0, .48) }; }
}
class P {
  constructor() { this.a = {}; this.v = {}; for (const k of KS) this.a[k] = this.v[k] = 0; this.g = {}; this.up = 0; this.look = null; this.ov = {}; this.nx = 0; this.mood = null; this.t = 0; }
  idle(S) { const q = this.r; this.b = { ude: q() < (this.age > 55 ? .34 : .2) ? 1 : 0, ma: q() < .2 ? .5 : 0, sag: q() < .25 ? .35 : .06, yaw: (q() - .5) * .16, nemu: S.nap?.includes(this) ? 1 : 0 }; this.nx = 1.5 + q() * 6; }
  // いまの、めざす値
  T(k, S) { const o = this.ov[k]; if (o !== undefined && o !== null) return o; if (k === 'te') return this.up; if (this.look && (k === 'yaw' || k === 'mi' || k === 'tw')) return this.look[k] || 0; if (k === 'tw') return 0; if (k === 'nemu') return S.mode || this.look ? 0 : this.b.nemu; if (k === 'ude') return this.up > .1 || S.mode === 'clap' ? 0 : this.b.ude; const v = this.g[k]; return v !== undefined ? v : this.b[k] || 0; }
  step(dt, S) {
    this.t += dt; if (dt && !S.mode && this.t > this.nx && !this.up) { const q = this.r, c = q(); this.g = {}; this.nx = this.t + 1.2 + q() * 2.2; if (this.gg) { this.gg = 0; this.nx = this.t + 2.5 + q() * 7; } else { this.gg = 1; if (c < .34) this.g = { yaw: (q() < .5 ? -1 : 1) * (.35 + q() * .45) }; else if (c < .54) this.g = { sag: .7, yaw: (q() - .5) * .3 }; else if (c < .66) { const d = q() < .5 ? 1 : -1, o = S.nei(this, -d); if (o && !o.b.nemu && !this.b.nemu) { this.g = { hiso: d, yaw: 0 }; o.g = { hiso: -d * .7, yaw: 0 }; o.gg = 1; o.nx = this.nx = this.t + 2.6 + q() * 2; o.nx = o.t + 2.8; } } else if (c < .78) this.b.ude = this.b.ude ? 0 : 1; else if (c < .9) this.g = { ma: .8 }; else this.g = { yaw: 0, sag: 0 }; } }
    const n = max(1, Math.ceil(dt / .034)), h = dt / n; for (const k of KS) { const T = this.T(k, S), [K, C] = PR[k], sl = k === 'te' ? this.slow || 1 : 1; let a = this.a[k], v = this.v[k]; for (let i = 0; i < n && h > 0; i++) { v += (K * sl * sl * (T - a) - C * sl * v) * h; a += v * h; } this.a[k] = a; this.v[k] = v; }
  }
  put(p) { if (!this.me) p.ry = this.ry + this.a.tw; for (const k of KS) if (k !== 'tw') p[k] = k === 'yaw' || k === 'mi' || k === 'hiso' ? this.a[k] : clamp(this.a[k], 0, 1.04); p.mood = this.a.nemu > .5 ? 'nemu' : this.mood; }
}
export { P as Hitori, wrap };
