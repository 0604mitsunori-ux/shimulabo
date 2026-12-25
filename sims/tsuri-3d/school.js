// 釣りシミュレーター 3D：魚の動き（泳ぐ・えさに近づく・つつく・逃げる）と、水しぶき
import { THREE, V3, clamp, lerp, smooth, damp, rng, reduced } from '../../assets/cine/core.js';
import { Fish, SP } from './fish.js';
import { bedY } from './under.js';
import { depthAt } from './lake.js';
const PI = Math.PI, r = rng(99), wrap = a => { a = (a + PI) % (PI * 2); return a < 0 ? a + PI : a - PI; };
// 1匹：目標へ向かって、尾をふって進む
export class Swimmer extends Fish {
  constructor(c, L, id, cm, seed) { super(c, L, id, cm, seed); this.sp = 0; this.goal = V3(); this.want = .2; this.mode = 'free'; this.wt = 0; this.wr = 0; this.home = V3(); this.rng = rng(seed * 17 + 3); }
  size(cm) { this.cm = cm; this.len = cm / 100; this.root.scale.setScalar(this.len); }
  heading(yaw, pitch = 0, sp = 0) { this.yaw = yaw; this.pitch = pitch; this.sp = sp; return this; }
  dir(o = V3()) { const c = Math.cos(this.pitch); return o.set(Math.cos(this.yaw) * c, Math.sin(this.pitch), -Math.sin(this.yaw) * c); }
  // 目標(goal)へ want の速さで
  steer(dt, { rate = 1, floor = true, stop = 0 } = {}) {
    const d = V3().subVectors(this.goal, this.p), D = d.length(), big = Math.sqrt(this.len / .3), mr = 2.6 / big * rate; const gy = D > .02 ? Math.atan2(-d.z, d.x) : this.yaw, gp = clamp(Math.atan2(d.y, Math.hypot(d.x, d.z) + .15), -.5, .5); const dy = wrap(gy - this.yaw), w = clamp(dy * 2.4, -mr, mr) * (.35 + .65 * clamp(this.sp / (this.len * .8 + .05))); this.wr = damp(this.wr, w, 6, dt); this.yaw += this.wr * dt; this.pitch = damp(this.pitch, gp, 2.6, dt); const near = stop ? clamp((D - stop) / (this.len + .25), 0, 1) : 1, ws = this.want * near * (1 - .45 * clamp(Math.abs(dy) / 1.6)); this.sp = damp(this.sp, ws, ws > this.sp ? 2.2 : 1.6, dt); this.p.addScaledVector(this.dir(), this.sp * dt);
    if (floor) this.keep(); this.motor(dt); return D;
  }
  // 口の先を tgt に向けて、off だけはなれて止まる
  face(dt, tgt, off, k = 3) { const d = V3().subVectors(tgt, this.p), gy = Math.atan2(-d.z, d.x), gp = clamp(Math.atan2(d.y, Math.hypot(d.x, d.z)), -.6, .6), w = clamp(wrap(gy - this.yaw) * 3, -2.4, 2.4); this.wr = damp(this.wr, w, 7, dt); this.yaw += this.wr * dt; this.pitch = damp(this.pitch, gp, 3.5, dt); const D = this.dir(), v = V3().copy(tgt).addScaledVector(D, -this.len * .5 - off).sub(this.p).multiplyScalar(k); const m = .9 + this.len * 1.2; if (v.length() > m) v.setLength(m); this.p.addScaledVector(v, dt); this.sp = damp(this.sp, Math.max(0, v.dot(D)), 6, dt); this.keep(); this.motor(dt); return d.length() - this.len * .5; }
  keep() { const h = this.S.body[7][2] * this.len, y0 = bedY(this.p.x, this.p.z) + h + .03, y1 = -.05 - this.S.body[7][1] * this.len; if (this.p.y < y0) this.p.y = lerp(this.p.y, y0, .2); if (this.p.y > y1 && y1 > y0) this.p.y = lerp(this.p.y, y1, .2); }
  motor(dt) { const s = this.sp / Math.max(.08, this.len); this.beat = clamp(.42 + s * .95, .42, 7) / Math.pow(this.len / .3, .12); this.amp = clamp(.30 + s * .42 + Math.abs(this.wr) * .12, .2, 1.35); this.turn = clamp(-this.wr * .62 / Math.max(.5, Math.sqrt(this.len / .3)), -1.1, 1.1); this.pec = s < .5 ? .42 : .08; this.pecHz = s < .5 ? 4.2 : 1.2; this.roll = damp(this.roll, clamp(this.wr * -.12, -.25, .25), 4, dt); this.step(dt); }
  wander(dt, cam) { this.wt -= dt; if (this.wt < 0 || this.p.distanceTo(this.goal) < this.len + .15) { this.wt = 3 + this.rng() * 6; const a = this.rng() * 6.283, R = this.rad * Math.sqrt(this.rng()); const x = this.home.x + Math.cos(a) * R, z = Math.min(-1.2, this.home.z + Math.sin(a) * R), dp = Math.max(.5, depthAt(x, z)); this.goal.set(x, -dp * clamp(this.lv + (this.rng() - .5) * .22, .12, .93), z); this.want = this.len * (.35 + this.rng() * .75) + .05; } if (cam && cam.y < .4) { const d = V3().subVectors(this.p, cam); const D = d.length(); if (D < .75 + this.len * 1.1) { d.y = 0; d.normalize(); this.goal.copy(this.p).addScaledVector(d, 1.6); this.want = this.len * 1.5 + .15; this.wt = 1.6; } } this.steer(dt); }
}
export const INFO = { oikawa: [.25, 3.2], funa: [.8, 2.6], ugui: [.55, 4.2], niji: [.5, 5], koi: [.86, 4], namazu: [.92, 2.5], nushi: [.94, 2] };
export class School {
  constructor(c, L) { this.c = c; this.L = L; this.all = []; this.by = {}; }
  add(id, n, x, z) { for (let i = 0; i < n; i++) { const S = SP[id], cm = lerp(S.cm[0], S.cm[1], .25 + r() * .6), f = new Swimmer(this.c, this.L, id, cm, this.all.length + 1); f.home.set(x, 0, z); [f.lv, f.rad] = INFO[id]; const a = r() * 6.28, R = f.rad * Math.sqrt(r()), X = x + Math.cos(a) * R, Z = Math.min(-1.5, z + Math.sin(a) * R); f.p.set(X, -Math.max(.4, depthAt(X, Z)) * f.lv, Z); f.goal.copy(f.p); f.heading(r() * 6.28, 0, .1); this.all.push(f); (this.by[id] ||= []).push(f); } return this; }
  step(dt, cam) { const cp = cam.position; for (const f of this.all) { const D = f.p.distanceTo(cp), vis = f.mode !== 'off' && (cp.y < .5 ? D < 15 + f.len * 4 : D < 24); f.root.visible = vis; f.fins.visible = D < 9 + f.len * 8; f.body.castShadow = D < 7 + f.len * 3; if (f.mode === 'free') f.wander(dt, cp); } }
  pick(id, from) { const A = this.by[id] || []; return A.filter(f => f.mode === 'free').sort((a, b) => a.p.distanceTo(from) - b.p.distanceTo(from))[0] || A[0]; }
}
// ───── 水しぶき ─────
export class Splash {
  constructor(c, w) { this.c = c; this.w = w; const N = this.N = 150, g = new THREE.SphereGeometry(1, 8, 6), m = new THREE.MeshPhysicalMaterial({ color: 0xe8f4f4, roughness: .05, metalness: .0, transparent: true, opacity: .75 }); this.o = new THREE.InstancedMesh(g, m, N); this.o.frustumCulled = false; this.o.userData.noMirror = true; this.o.count = 0; c.scene.add(this.o); this.P = []; this.m4 = new THREE.Matrix4(); }
  at(x, z, k = 1) { this.w.ring(x, z, k * .3); if (reduced()) return; const n = Math.round(46 * Math.min(1.6, k)); for (let i = 0; i < n; i++) { const a = r() * 6.28, v = (.35 + r() * .9) * Math.sqrt(k), u = 1.1 + r() * 2.1 * Math.sqrt(k); this.P.push({ p: V3(x + Math.cos(a) * .03, .01, z + Math.sin(a) * .03), v: V3(Math.cos(a) * v, u, Math.sin(a) * v), s: (.0022 + r() * r() * .0085) * Math.sqrt(k) }); } if (this.P.length > this.N) this.P.splice(0, this.P.length - this.N); }
  step(dt) { const S = V3(), q = new THREE.Quaternion(); this.P = this.P.filter(d => { d.v.y -= 9.8 * dt; d.p.addScaledVector(d.v, dt); return d.p.y > -.02; }); this.o.count = this.P.length; this.o.visible = this.P.length > 0; this.P.forEach((d, i) => { const l = d.v.length(); q.setFromUnitVectors(V3(0, 1, 0), d.v.clone().normalize()); this.m4.compose(d.p, q, S.set(d.s, d.s * (1 + l * .35), d.s)); this.o.setMatrixAt(i, this.m4); }); if (this.P.length) this.o.instanceMatrix.needsUpdate = true; }
}
