// 東京タイピング 3D：①電車が走る場面。空・町・線路・電車・カメラをまとめて動かす
import { THREE, V3, clamp, lerp, rng, damp } from '../../assets/cine/core.js';
import { Town } from './town.js';
import { Way } from './way.js';
import { Train, FL, TIP, PIT, uIn } from './train.js';
import { Fall, Fx } from './fx.js';
import { cab } from './cab.js';
import { GU, lights, litOf, sunOf } from './glo.js';
export const TS = 10;
const D = { lift: [.004, .006, .011], gain: [1.02, 1.0, .99], sat: 1.20, con: .20, vig: .18 }, E = { lift: [.012, .006, .015], gain: [1.06, .99, .93], sat: 1.14, con: .14, vig: .26 }, N = { lift: [.004, .007, .018], gain: [.99, 1.0, 1.05], sat: 1.12, con: .11, vig: .28 }, mixL = (a, b, k) => ({ lift: a.lift.map((x, i) => lerp(x, b.lift[i], k)), gain: a.gain.map((x, i) => lerp(x, b.gain[i], k)), sat: lerp(a.sat, b.sat, k), con: lerp(a.con, b.con, k), vig: lerp(a.vig, b.vig, k) }), st = (a, b, x) => { const k = clamp((x - a) / (b - a)); return k * k * (3 - 2 * k); };
// 見る所： off=先頭からのずれ（m）
export const VW = { side: { off: -12.5, y: 5.1, z: -1.5, th: .34, ph: .075, dist: 38, fov: 31 }, front: { off: -5.5, y: 2.5, z: -2, th: 1.13, ph: .085, dist: 25, fov: 34 }, sky: { off: 4, y: -4, z: -16, th: .46, ph: .60, dist: 128, fov: 30 } };
const VM = { side: { off: -8.5, dist: 40, y: 5.0 }, front: { off: -4.5, dist: 27 }, sky: { off: 2, dist: 140 } };
const BAKE = [.0, .10, .34, .52, .62, .68, .74, .84, 1.01];
export class RunScene {
  constructor(c, M, Mo, sky, folk) { this.c = c; this.M = M; this.Mo = Mo; this.sky = sky; this.folk = folk; this.G = new THREE.Group(); c.scene.add(this.G); this.view = 'side'; this.key = ''; this.X = 0; this.T = -1; this.eT = -1; this.nb = 1; this.lag = 0; this.jit = 0; this.pv = 0; }
  async build(nx, lite) {
    const own = async f => { const n0 = this.c.scene.children.length; await f(); for (const o of this.c.scene.children.slice(n0)) this.G.add(o); };
    this.lite = lite; const c = this.c; await own(async () => { this.town = new Town(c, this.M); await this.town.build(nx, lite); this.way = new Way(c, this.M, this.folk, this.Mo); await this.way.build(nx); this.train = new Train(c, this.M, this.folk); await this.train.build(nx, lite); this.fall = new Fall(c); this.fx = new Fx(c); this.cab = cab(this.M); this.G.add(this.cab.G); });
    this.hm = new THREE.HemisphereLight(0x7f93d8, 0xa88058, 0); this.G.add(this.hm); this.sp = new THREE.SpotLight(0xfff0d2, 0, 90, .24, .8, 1.2); this.G.add(this.sp, this.sp.target); this.nose = this.train.cars[0].children.filter(o => ['livN', 'hd', 'tl'].includes(o.name)); this.inn = this.train.cars[0].children.find(o => o.name === 'inn'); return this;
  }
  // 新しい旅：季節と天気の決め方は、元のページと同じ式
  reset(sc) { const R = rng(sc.seed + 9), a = R() * 4 | 0, q = R(); this.sc = sc; this.sea = sc.sea ?? a; this.wx = sc.wx ?? (q < .6 ? 0 : q < .82 ? 1 : 2); const snow = this.sea === 3 && this.wx > 0, rain = this.wx === 2 && this.sea !== 3; this.town.reset(sc, this.sea); this.way.reset(sc); this.fx.clear(); GU.uSW.value.set(snow ? .92 : 0, rain ? 1 : 0); this.fall.set(rain ? 4 : snow ? 3 : this.sea === 0 ? 1 : this.sea === 2 ? 2 : 0, this.lite); this.T = this.eT = -1; this.nb = 1; this.cut = true; this.X = 0; this.lag = 0; }
  tod(T, dt, full) {
    const s = sunOf(T), lit = litOf(T), wx = this.wx, c = this.c, nt = st(.655, .765, T), dusk = st(.48, .64, T) * (1 - nt), k = this.sky; if (full || Math.abs(T - this.T) > .0035) {
      const q = this.T < 0, bk = BAKE.findIndex((b, i) => T < BAKE[i + 1]), bake = this.nb || bk !== this.bk; this.T = T; this.bk = bk; this.nb = 0; k.set({ sun: { el: s.el, az: s.az }, turb: [2.0, 3.2, 3.6][wx] + dusk * .6, clouds: [.40, .80, .97][wx], cirrus: [.8, .5, .2][wx], power: [1.3, .52, .28][wx], fog: [.00110, .0018, .0024][wx] * (1 + nt * .35), moon: { el: 34, az: 128 }, moonK: 2.4, moonPower: 1.9 * [1, .6, .4][wx], gain: lerp(1, 1.12, dusk), ground: 0x807c70, area: this.area(), center: [this.X, 0, -8] }, bake);
      if (bake) { this.eT = T; k.own = 'run'; } else if (q || Math.abs(T - this.eT) > .045) { this.eT = T; c.env(k.es, 1); }
      const L = T < .10 ? mixL(E, D, st(0, .12, T)) : mixL(mixL(D, E, dusk), N, nt); c.look(L); c.o.exposure = lerp(lerp([.90, .98, 1.02][wx], 1.14, dusk), 1.45, nt); c.o.bloom = lerp(.34, .62, lit); c.o.threshold = lerp(1.35, 1.0, nt); c.envK(lerp(lerp([.86, 1.1, 1.15][wx], 1.25, dusk), 2.4, nt)); this.hm.intensity = nt * 1.05 + dusk * .95 * (1 - nt); lights(Math.max(lit, wx === 2 ? .30 : wx ? .12 : 0)); uIn.value = lerp(.30, .62, lit); this.sp.intensity = 420 * clamp(lit * 1.2 - .15); this.town.hue(k.horC, k.zen, lit, wx); const li = this.fall.u.li.value; li.setRGB(lerp(1, .34, nt), lerp(1, .38, nt), lerp(1, .52, nt)); if (this.sea === 0 || this.sea === 2) li.multiplyScalar(lerp(1, 1.3, nt)); this.st = lit;
    }
  }
  area() { return this.view === 'sky' ? 105 : this.view === 'cab' ? 70 : this.view === 'front' ? 58 : 46; }
  // 影の中心を電車について動かす（1マスずつ動かして、影のふちがちらつかないように）
  shade() { const c = this.c, L = c.sunL, a = this.area(), n = L.shadow.mapSize.x, d = L.position.clone().sub(L.target.position).normalize(), r = V3(0, 1, 0).cross(d).normalize(), u = d.clone().cross(r), p = V3(this.X + (this.view === 'cab' ? 45 : this.view === 'front' ? -16 : -6), 0, this.view === 'sky' ? -20 : -9), g = 2 * a / n, q = p.dot(r), w = p.dot(u); p.addScaledVector(r, Math.round(q / g) * g - q).addScaledVector(u, Math.round(w / g) * g - w); L.target.position.copy(p); L.position.copy(p).addScaledVector(d, a * 2.4); L.target.updateMatrixWorld(); if (L.shadow.camera.right !== a) { const s = L.shadow.camera; s.left = s.bottom = -a; s.right = s.top = a; s.near = a * .2; s.far = a * 5.2; s.updateProjectionMatrix(); L.shadow.normalBias = a / 900; } }
  miss() { this.fx.spark(this.X); this.c.shake(1.1); this.c.flash(0xbe2814, .17, .32); this.jit = 1; }
  word(t, good) { this.fx.word(t, good, this.X - (this.view === 'front' ? 1 : 5)); }
  tick(dt, t, s) {
    if (!this.sc || !s) return; const c = this.c, X = s.x / TS, v = s.v / TS, a = s.a / TS, dx = X - this.X, jump = Math.abs(dx) > 25 || this.cut, vw = this.view, mob = c.cw / c.ch < 1.45; this.X = X; GU.uT.value = t; this.tod(s.T, dt, jump && this.T < 0);
    this.lag = damp(this.lag, clamp(a, -9, 9) * .16, 2.2, dt); this.jit = Math.max(0, this.jit - dt * 2.4);
    this.town.tick(X, dt, vw); this.folk.begin(); this.way.tick(X, dt, vw); const cab = vw === 'cab'; this.train.tick(dt, X, v, a, t, vw === 'in'); this.folk.end(); this.fx.tick(dt, t, X, v, s.c || 0, vw);
    for (const o of this.nose) o.visible = !cab; this.cab.G.visible = cab; if (cab) this.cab.tick(X, v, a, this.train.cars[0].rotation.x);
    this.sp.position.set(X + .3, 1.5, 0); this.sp.target.position.set(X + 40, -.6, 0); this.sp.target.updateMatrixWorld(); this.G.updateMatrixWorld;
    const nr = cab || vw === 'in' ? .10 : vw === 'sky' ? 6 : .6; if (c.cam.near !== nr) { c.cam.near = nr; c.cam.updateProjectionMatrix(); }
    // カメラ
    const free = cab || vw === 'in'; if (free) {
      if (!c.free || jump) { this.lk = null; } const car = this.train.cars[1].position.x, bob = Math.sin(X * .7) * .012 * Math.min(1, v / 14); c.free = cab ? (cam, d) => { cam.position.set(this.X - 3.25, 2.60 + bob, .02); cam.up.set(0, 1, 0); cam.lookAt(this.X + 40, .2 - clamp(a, -8, 8) * .12, -1.2); this.fov(64, d); } : (cam, d) => { cam.position.set(car - 6.2, FL + 1.66 + bob, .26); cam.lookAt(car + 3, FL + 1.30 + bob, -.52); this.fov(62, d); }; c.noDrag = true;
    } else { if (c.free) { c.free = null; c.fov = c.fovT = 0; this.key = ''; this.cut = true; } c.noDrag = false; const W = { ...VW[vw], ...(mob ? VM[vw] : {}) }, low = mob && this.low, k = vw + mob + low, off = W.off + this.lag * (vw === 'sky' ? 2 : 1), tg = [X + off, W.y - (low ? { side: 2.9, front: 1.5, sky: 9 }[vw] : 0), W.z]; if (this.og) Object.assign(W, this.og); if (k !== this.key || jump || this.cut) { const sn = this.cut || jump || !this.key; this.key = k; c.view({ tgt: this.og?.tgt ? [X + this.og.tgt[0], this.og.tgt[1], this.og.tgt[2]] : tg, dist: W.dist, th: W.th, ph: W.ph, fov: W.fov }, { snap: sn, k: 2.6 }); } else { c.c0.tgt.x += dx; c.c1_.tgt.x = this.og?.tgt ? X + this.og.tgt[0] : tg[0]; } }
    this.cut = false; const cp = c.cam.position; this.fall.tick(t, free ? V3(X + (cab ? 26 : -20), 4, 0) : V3(X - 6, 6, 4), vw === 'in' ? 0 : v * .5, X); this.shade();
  }
  fov(f, d) { const c = this.c, a = c.cam.aspect, h = Math.tan(f * Math.PI / 360), v = a > 1.5 ? 2 * Math.atan(h / a * 1.5) : f * Math.PI / 180; const g = v * 180 / Math.PI; if (Math.abs(c.cam.fov - g) > .05) { c.cam.fov = g; c.cam.updateProjectionMatrix(); } void d; }
  show(v) { this.G.visible = v; if (v) { this.cut = true; this.T = this.eT = -1; if (this.sky.own !== 'run') this.nb = 1; this.key = ''; if (this.sc) GU.uSW.value.set(this.sea === 3 && this.wx > 0 ? .92 : 0, this.wx === 2 && this.sea !== 3 ? 1 : 0); } }
}
void TIP; void PIT;
