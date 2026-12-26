// 3Dの演出：犬の動きまわり・ボール・リード・カメラ
import { THREE } from './world.js';
import { Dog } from './dog.js';
const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), S = Math.sin, TAU = Math.PI * 2, cl = (x, a, b) => Math.max(a, Math.min(b, x)), R = (a, b) => a + Math.random() * (b - a), PI = Math.PI;
const H = (x, z) => 1.5 * Math.exp(-(((x - .4) / 9) ** 2 + ((z + 5) / 7) ** 2)) + .12 * S(x * .5) * S(z * .4);
export const floorY = (id, x, z) => { if (/^living/.test(id)) return Math.hypot(x + .15, z - .15) < 1.25 ? .021 : .001; if (id === 'shop.day') return .017; if (/^walk/.test(id)) return .014; if (id === 'vet.day') return .891; if (id === 'cafe.day') return Math.hypot(x + .35, z - .35) < .77 ? .022 : .001; if (id === 'sea.day') { const u = cl((9 - z) / 15.2, 0, 1); return .425 - .52 * Math.pow(Math.min(1, u * 1.03), 1.3); } if (id === 'hill.eve') return H(x, z) - 1.15; return .012; };
// 小さな道具（ボール・お皿・リードなど）
const PV = `varying vec3 vN,vW,vC;varying float vD;attribute vec3 color;void main(){vC=color;vec4 p=modelMatrix*vec4(position,1.);vN=normalize(mat3(modelMatrix)*normal);vW=p.xyz;vec4 q=viewMatrix*p;vD=-q.z;gl_Position=projectionMatrix*q;}`;
const PF = `varying vec3 vN,vW,vC;varying float vD;uniform vec3 sunD,sunC,ambU,ambD,ambF;uniform float gl;void main(){vec3 N=normalize(vN),V=normalize(cameraPosition-vW);if(dot(N,V)<0.)N=-N;vec3 o=vC*(mix(ambD,ambU,N.y*.5+.5)+ambF+sunC*max(dot(N,sunD),0.)*.8);float s=pow(max(dot(N,normalize(V+normalize(vec3(.3,1.,.4)))),0.),40.);o+=vec3(1.)*s*gl*dot(ambU+ambF+sunC*.3,vec3(.33))*.8;gl_FragColor=vec4(o,vD*.01);}`;
const lin = h => new THREE.Color(h).convertSRGBToLinear();
export function prop(parts, { gl = .4, blob = 0, by = 0 } = {}) {
  const P = [], N = [], C = [], I = []; for (const [g, m, c] of parts) { const q = g.clone().applyMatrix4(m || new THREE.Matrix4()), k = lin(c), b = P.length / 3; q.computeVertexNormals(); P.push(...q.attributes.position.array); N.push(...q.attributes.normal.array); for (let i = 0; i < q.attributes.position.count; i++) C.push(k.r, k.g, k.b); I.push(...[...q.index.array].map(i => i + b)); }
  const g = new THREE.BufferGeometry(), F = a => new THREE.Float32BufferAttribute(a, 3); g.setAttribute('position', F(P)); g.setAttribute('normal', F(N)); g.setAttribute('color', F(C)); g.setIndex(I); return mesh(g, gl, blob, by);
}
function mesh(g, gl, blob = 0, by = 0) { const u = { sunD: { value: V(0, 1, 0) }, sunC: { value: V() }, ambU: { value: V(.5, .5, .5) }, ambD: { value: V(.3, .3, .3) }, ambF: { value: V() }, gl: { value: gl } }; const m = new THREE.Mesh(g, new THREE.ShaderMaterial({ vertexShader: PV, fragmentShader: PF, uniforms: u, side: THREE.DoubleSide })); m.frustumCulled = false; m.userData = { blob, by, light: (s, a) => { u.sunD.value.copy(s.common.sunD.value); u.sunC.value.copy(s.common.sunC.value); u.ambU.value.copy(a.u); u.ambD.value.copy(a.d); u.ambF.value.copy(a.f); } }; return m; }
const M = (x, y, z, sx = 1, sy = sx, sz = sx, rx = 0, ry = 0, rz = 0) => new THREE.Matrix4().compose(V(x, y, z), new THREE.Quaternion().setFromEuler(new THREE.Euler(rx, ry, rz)), V(sx, sy, sz)), SP = new THREE.SphereGeometry(1, 22, 16), lathe = p => new THREE.LatheGeometry(p.map(q => new THREE.Vector2(...q)), 34);
export const PROPS = {
  ball: () => prop([[SP, M(0, 0, 0, .034), '#cfe04a'], [new THREE.TorusGeometry(.0335, .0022, 6, 36), M(0, 0, 0, 1, 1, 1, .5, .4), '#f7f8ec']], { gl: .15, blob: .036 }),
  bowl: () => prop([[lathe([[.001, .004], [.070, .004], [.092, .0], [.082, .046], [.076, .046], [.066, .014], [.001, .012]]), null, '#f7f3ea'], [lathe([[.001, .038], [.04, .037], [.072, .030]]), null, '#8a5a34'], ...Array.from({ length: 26 }, (_, i) => [SP, M(Math.cos(i * 2.4) * .0115 * Math.sqrt(i), .038 + (i % 3) * .003, S(i * 2.4) * .0115 * Math.sqrt(i), .0085, .006, .0085), ['#9a6537', '#7d4e2b', '#b07a45', '#d9743f'][i % 4]])], { gl: .5, blob: .085 }),
  brush: () => prop([[new THREE.BoxGeometry(.085, .014, .045), null, '#f3c44e'], [new THREE.CylinderGeometry(.009, .011, .11, 14), M(.09, .006, 0, 1, 1, 1, 0, 0, PI / 2 + .12), '#f3c44e'], ...Array.from({ length: 28 }, (_, i) => [new THREE.CylinderGeometry(.0011, .0011, .018, 5), M(-.034 + (i % 7) * .0112, -.014, -.015 + (i / 7 | 0) * .010), '#dfe4e8'])], { gl: .6 }),
  bone: () => prop([[new THREE.CylinderGeometry(.010, .010, .07, 14), M(0, 0, 0, 1, 1, 1, 0, 0, PI / 2), '#e7c08a'], ...[-1, 1].flatMap(a => [-1, 1].map(b => [SP, M(a * .038, b * .010, 0, .014), '#e7c08a']))], { gl: .3, blob: .02 }),
};
class Leash { // 首輪から、手もとへ
  constructor() { const n = this.n = 22, k = 6, g = new THREE.BufferGeometry(), I = []; this.p = new Float32Array((n + 1) * k * 3); this.nn = new Float32Array(this.p.length); const c = new Float32Array(this.p.length), q = lin('#2f9fc4'); for (let i = 0; i < c.length; i += 3) { c[i] = q.r; c[i + 1] = q.g; c[i + 2] = q.b; } for (let i = 0; i < n; i++) for (let j = 0; j < k; j++) { const a = i * k + j, b = i * k + (j + 1) % k; I.push(a, b, a + k, b, b + k, a + k); } g.setAttribute('position', new THREE.BufferAttribute(this.p, 3)); g.setAttribute('normal', new THREE.BufferAttribute(this.nn, 3)); g.setAttribute('color', new THREE.BufferAttribute(c, 3)); g.setIndex(I); this.m = mesh(g, .3); this.k = k; }
  set(a, b, sag) { const { n, k, p, nn } = this; for (let i = 0; i <= n; i++) { const t = i / n, c = a.clone().lerp(b, t); c.y -= S(t * PI) * sag; const d = b.clone().sub(a).normalize(), x = V(d.z, 0, -d.x).normalize(), y = V().crossVectors(d, x); for (let j = 0; j < k; j++) { const q = j / k * TAU, X = Math.cos(q), Y = S(q), o = (i * k + j) * 3; for (const [e, f] of [[0, 'x'], [1, 'y'], [2, 'z']]) { nn[o + e] = x[f] * X + y[f] * Y; p[o + e] = c[f] + nn[o + e] * .0052; } } } const g = this.m.geometry.attributes; g.position.needsUpdate = g.normal.needsUpdate = true; }
}
// ---- 1ぴきの動きまわり
export class Pet {
  constructor(st, dog, o = {}) { this.st = st; this.d = dog; this.area = o.area || [-.1, .4, .62]; this.mode = 'idle'; this.t = R(0, 1); this.go = null; this.energy = o.energy ?? .7; this.lookCam = 1; this.main = !!o.main; }
  // 歩いて（走って）行く
  to(x, z, { act = 'walk', v, face } = {}) { const s = this.d.size, k = { walk: .42, run: 1.35, hop: .5, limp: .2 }[act] || .4; return new Promise(ok => { this.go?.ok(); this.go = { x, z, v: (v || k) * (.55 + .45 * s), face, ok }; this.d.spd = act === 'walk' ? 1.05 : .8; this.d.play(act, { fade: .16 }); }); }
  play(a, o) { this.go = null; this.d.play(a, o); return this; }
  hold(a, o) { this.mode = 'hold'; return this.play(a, o); }
  idle() { this.mode = 'idle'; this.t = .2; return this; }
  turn(a) { this.face = a; }
  camA() { const c = this.st.w.cam.position, p = this.d.pos; return Math.atan2(c.x - p.x, c.z - p.z); }
  next() {
    const d = this.d, e = this.energy * (d.age < 1 ? 1.25 : d.age > 10 ? .45 : 1), q = Math.random(), [x, z, r] = this.area, rp = () => { const a = R(0, TAU), l = Math.sqrt(Math.random()) * r; return [x + Math.cos(a) * l, z + S(a) * l * .8]; }; this.face = null; const T = (a, t) => { d.play(a); this.t = t; if (a !== 'spin') this.face = this.camA() + R(-.25, .25); };
    if (this.sick) return T(q < .6 ? 'lie' : 'sleep', R(5, 8)); if (this.low) return T(q < .5 ? 'sad' : 'lie', R(3, 6));
    if (q < .30 * e) return T('hop', R(1.4, 2.6)); if (q < .42 * e) return T('spin', 1.1); if (q < .52 * e) return T('bow', R(1.2, 2.2)); if (q < .74 * e) { const p = rp(); this.to(...p, { act: Math.random() < .6 ? 'run' : 'walk' }); this.t = 4; return; }
    if (q < .86) { const p = rp(); this.to(...p); this.t = 5; return; } const L = d.age > 10 ? ['lie', 'sleep', 'lie', 'sit'] : ['sit', 'happy', 'look', 'sit', 'sniff', 'lie', 'shake']; const a = L[Math.random() * L.length | 0]; T(a, a === 'shake' ? 1.1 : a === 'sleep' ? R(6, 10) : R(2, 3.6));
  }
  update(dt) {
    const d = this.d; if (this.go) { const g = this.go, dx = g.x - d.pos.x, dz = g.z - d.pos.z, L = Math.hypot(dx, dz), a = Math.atan2(dx, dz), e = Math.atan2(S(a - d.rot), Math.cos(a - d.rot)); d.rot += e * Math.min(1, dt * 9); const v = g.v * cl(Math.cos(e) * 1.2, .05, 1) * dt; if (L < Math.max(.03, v)) { this.go = null; if (g.face != null) this.face = g.face; if (this.mode === 'idle') { this.t = 0; } g.ok(); } else { d.pos.x += S(d.rot) * v; d.pos.z += Math.cos(d.rot) * v; } }
    else if (this.face != null) { const e = Math.atan2(S(this.face - d.rot), Math.cos(this.face - d.rot)); d.rot += e * Math.min(1, dt * 5); }
    if (this.mode === 'idle') { this.t -= dt; if (this.t <= 0 && !this.go) this.next(); }
    if (this.path) { const v = this.path * dt; d.pos.x += S(d.rot) * v; d.pos.z += Math.cos(d.rot) * v; }
    const y = floorY(this.st.id, d.pos.x, d.pos.z); d.pos.y += (y - d.pos.y) * Math.min(1, dt * 14); d.look = this.look || (this.lookCam ? this.st.w.cam.position : null); d.update(dt);
  }
}
// ---- 舞台
export class Stage {
  constructor(w, geo) { this.w = w; this.geo = geo; this.pets = []; this.fxs = []; this.id = ''; this.sh = [0, 0]; this.shT = [0, 0]; this.last = 0; w.over.push(dt => this.tick(dt)); }
  async scene(id, { on } = {}) { const w = this.w; const s = await w.go(id, { cut: true, on }); void s; this.id = id; this.reset(); return this; }
  reset() { for (const p of this.pets) p.go?.ok(); this.w.clearDogs(); this.pets = []; this.fxs = []; this.lsh = null; this.follow = null; this.w.dn = 2.4; }
  shells() { return this.w.q >= 2 ? 16 : this.w.q >= 1 ? 12 : 8; }
  dog(coat, age, x, z, o = {}) { const d = new Dog(this.geo, { coat, age, shells: this.pets.length > 2 ? Math.min(10, this.shells()) : this.shells() }); d.pos.set(x, floorY(this.id, x, z), z); d.rot = o.rot ?? 0; d.hasCollar = o.collar ?? age > .25; Object.assign(d, o.x || {}); this.w.addDog(d); const p = new Pet(this, d, o); if (o.act) p.hold(o.act, { fade: 0 }); this.pets.push(p); p.update(0); return p; }
  prop(k, x = 0, y = 0, z = 0) { const m = PROPS[k](); m.position.set(x, y, z); this.w.addProp(m); return m; }
  drop(m) { m.removeFromParent(); this.w.props = this.w.props.filter(p => p !== m); }
  // カメラ：p,t,f。cut でいきなり
  cam(p, t, f = 34, { k = 2.2, cut = 0, dn } = {}) { this.follow = null; this.w.free = { p: V(...p), t: V(...t), f: this.fov(f), k, cut }; this.f0 = f; if (dn) this.w.dn = dn; if (cut) this.w.fvn = 0; }
  // 犬を追いかける：犬からの、ずらし
  // 近い角度へは、犬のまわりを回りこんで動く（体の中を通りぬけない）
  chase(pet, off, up = .22, f = 34, { k = 3.2, cut = 0, dn, turn = 0 } = {}) {
    this.f0 = f; const d = pet.d.pos, w = this.w, g0 = () => Math.max(d.y, this.lowY ?? -9), sz = .55 + .45 * pet.d.size; const o = V(...off); if (turn) o.applyAxisAngle(V(0, 1, 0), pet.d.rot);
    const T = [Math.atan2(o.x, o.z), Math.hypot(o.x, o.z), o.y, up * sz, 0, 0], P = w.fp, Q = w.ft; const N = cut || !P ? [...T] : [Math.atan2(P.x - d.x, P.z - d.z), Math.hypot(P.x - d.x, P.z - d.z), P.y - g0(), Q.y - d.y, Q.x - d.x, Q.z - d.z]; let e = T[0] - N[0]; e = Math.atan2(S(e), Math.cos(e)); N[0] = T[0] - e;
    const put = () => { const r = Math.max(N[1], .5), F = w.free; F.p.set(d.x + S(N[0]) * r, g0() + N[2], d.z + Math.cos(N[0]) * r); F.t.set(d.x + N[4], d.y + N[3], d.z + N[5]); };
    w.free = { p: V(), t: V(), f: this.fov(f), k: 1e3, cut: 1 }; if (cut) w.fvn = 0; if (dn) w.dn = dn; put(); this.follow = dt => { const a = 1 - Math.exp(-dt * k * .8); for (let i = 0; i < 6; i++) N[i] += (T[i] - N[i]) * a; put(); };
  }
  fov(f) { const a = this.w.cw / this.w.ch; return a < 1.15 ? Math.min(74, Math.atan(Math.tan(f * PI / 360) * Math.min(1.75, 1.15 / a)) * 360 / PI) : f; }
  refit() { if (this.w.free && this.f0) this.w.free.f = this.fov(this.f0); }
  // 画面の中で、犬を置く場所（UIをよけて、ずらす）
  shift(x, y, cut) { this.shT = [x, y]; if (cut) this.sh = [x, y]; }
  tick(dt) {
    const w = this.w; for (const p of this.pets) p.update(dt); for (const f of [...this.fxs]) if (f(dt) === false) this.fxs = this.fxs.filter(q => q !== f); this.follow?.(dt); const k = Math.min(1, dt * 3.2); this.sh[0] += (this.shT[0] - this.sh[0]) * k; this.sh[1] += (this.shT[1] - this.sh[1]) * k; const W = w.cw || 100, H2 = w.ch || 100; w.cam.setViewOffset(W, H2, this.sh[0] * W, this.sh[1] * H2, W, H2);
    if (this.lsh) { const d = this.lsh.p.d, b = d.bones[2], a = V(0, .272, .055).applyMatrix4(b), c = w.cam, r = V(1, 0, 0).applyQuaternion(c.quaternion), u = V(0, 1, 0).applyQuaternion(c.quaternion), f = V(0, 0, -1).applyQuaternion(c.quaternion); const h = this.lsh.h ? this.lsh.h(d) : c.position.clone().addScaledVector(f, .55).addScaledVector(r, .20).addScaledVector(u, -.42); this.lsh.l.set(a, h, .10 + .03 * S(w.t * 3)); }
  }
  leash(p, h) { const l = new Leash(); this.w.addProp(l.m); this.lsh = { p, l, h }; }
  head(p) { const q = p.d.headW.clone(); q.y += .1 * p.d.size; q.project(this.w.cam); return [q.x * .5 + .5, -q.y * .5 + .5]; }
  // ボール投げ：a→b へ弧をえがいて、はずむ
  throwBall(m, a, b, T = .8, h = .5) { return new Promise(ok => { let t = 0; const n = 3, y0 = floorY(this.id, b[0], b[2]) + .034; this.fxs.push(dt => { t += dt; const u = Math.min(1, t / T); m.rotation.x += dt * 9; if (u < 1) { m.position.set(a[0] + (b[0] - a[0]) * u, a[1] + (y0 - a[1]) * u + h * 4 * u * (1 - u), a[2] + (b[2] - a[2]) * u); return; } const q = (t - T) / .34, i = Math.floor(q); if (i >= n) { m.position.y = y0; ok(); return false; } const f = q - i, dx = (b[0] - a[0]) * .05 * q, dz = (b[2] - a[2]) * .05 * q; m.position.set(b[0] + dx, y0 + 4 * f * (1 - f) * .16 / (i * 1.8 + 1), b[2] + dz); }); }); }
  carry(m, p) { this.fxs.push(() => { if (!m.parent || m.userData.free) return false; m.position.copy(V(0, .300, .262).applyMatrix4(p.d.bones[3])); }); }
  snap(w = 480, h = 360) { const c = document.createElement('canvas'), s = this.w.r.domElement; c.width = w; c.height = h; const fd = this.w.fade; this.w.fade = 0; this.w.render(0); this.w.fade = fd; const k = Math.min(s.width / w, s.height / h) * .92, [hx, hy] = this.pets[0] ? this.head(this.pets[0]) : [.5, .5], W = w * k, H2 = h * k, x = cl(hx * s.width - W / 2, 0, s.width - W), y = cl(hy * s.height - H2 * .42, 0, s.height - H2); c.getContext('2d').drawImage(s, x, y, W, H2, 0, 0, w, h); return c.toDataURL('image/jpeg', .74); }
}
