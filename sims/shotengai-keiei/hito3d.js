// 商店街の3D：人の部品の入口（使い方は _analysis/shotengai-game/H/hito.md）
// const H = new Hito({ max:120 }); await H.ready; scene.add(H.group); const p = H.add({ who:'kin', seed:3, act:'walk', x:0, y:0, z:0, ry:0 }); 毎コマ H.tick(dt, { cam:camera.position, fov:camera.fov, h:画面の高さ })
import { THREE, clamp, rng } from './hito3d-geo.js';
import { PT, B, TX, META } from './hito3d-def.js';
import { bodySrc } from './hito3d-body.js';
import { Flock, Rig, mkPose, reset, blend, copyPose } from './hito3d-rig.js';
import { ACT, MOCHI, RUN_L, WALK_L } from './hito3d-act.js';
import { WHO, SHOPS, HAIR, look, faceOf } from './hito3d-cast.js';
import { people } from './hito3d-face.js';
import { hitoMats, LIGHT0, PRE } from './hito3d-mat.js';
export { PT, B, ACT, MOCHI, WHO, SHOPS, HAIR, LIGHT0, PRE, Flock, Rig, bodySrc, look, RUN_L, WALK_L };
const { max, min, floor, hypot, PI } = Math, ease = (v, a, k) => v + clamp(a - v, -k, k), KAI = ['te', 'yaw', 'mi', 'nemu', 'clap', 'ude', 'hiso', 'ma', 'sag', 'odo'];
const TR = { 2: 13200, 1: 6300, 0: 1700, [-1]: 1080, [-2]: 520 };   // 1人の三角形の、おおよその数（細かさごと）
// 1度だけ作って、みんなで使いまわす物（形5段階・模様の絵）。いま作っている最中なら、それを待つ
let SRC = null, ARR = null;
export class Person {
  constructor(H, row, o) { this.H = H; this.row = row; this.alive = true; this.x = this.y = this.z = this.ry = 0; this.sp = 0; this.rate = 1; this.act = 'stand'; this.v = 0; this.t = this.at = this.roll = 0; this.fade = 1; this.want = 1; this.tb = 1; this.P = mkPose(); this.F = mkPose(); this.Q = mkPose(); this.add = null; this.lod = 0; this.dirty = true; this.A = [1, 1, 0, 0]; this.E = [0, 0, 0, 0]; this.Fc = [0, 0, 0, 0, 0, 0]; this.init(o); }
  init(o) { this.seed = o.seed ?? 1; this.ph = o.ph ?? rng(this.seed * 31 + 5)(); this.L = look(o, this.seed, o.cold ?? this.H.o.cold); if (o.style) { const c = o.style; if (c.col) for (const k in c.col) this.L.col[k] = c.col[k]; if (c.parts) this.L.parts = c.parts.slice(); for (const k of ['wt', 'wl', 's', 'hs', 'pat', 'where', 'mochi', 'eye', 'mouth', 'th']) if (c[k] !== undefined) this.L[k] = c[k]; } this.t = this.ph * 37; this.fade = o.fade ?? 1; this.face = o.face2 ?? null; for (const k of KAI) if (o[k] !== undefined) this[k] = o[k]; this.set(o); this.tb = 1; this.mo = this._mo(); this.H.rig.colors(this.row, this.L.col); }
  // x,y,z,ry=場所と向き（いつでも変えてよい） act=しぐさ v=しぐさの種類 sp=速さ(m/秒) want=0 でうすくなって消える mood=顔（null でしぐさにまかせる） mochi=持ち物 k・sh・te…=しぐさの値
  set(o) {
    for (const k of ['x', 'y', 'z', 'ry', 'sp', 'rate', 'want', 'yaw', 'mood', 'k2', 'sh', 'hold', 'off', 'glow', ...KAI]) if (o[k] !== undefined) this[k] = o[k]; if (o.shut !== undefined) this.k = o.shut; if (o.add !== undefined) { this.add = o.add; this.dirty = true; } if (o.mochi !== undefined) { this.L.mochi = o.mochi; this.dirty = true; }
    if (o.act !== undefined && (o.act !== this.act || (o.v !== undefined && o.v !== this.v) || o.again)) { copyPose(this.P, this.F); this.tb = 0; this.act = ACT[o.act] ? o.act : 'stand'; this.at = 0; this.dirty = true; } if (o.v !== undefined) this.v = o.v; this.mo = this._mo(); return this;
  }
  _mo() { const a = ACT[this.act], m = this.L.mochi || ''; return a && (a.mo || m === 'neko' && ['agura', 'seiza', 'sit'].includes(this.act)) ? m : ''; }
  parts() { const L = this.L, a = ACT[this.act] || {}, p = ['head', ...L.parts, a.fist ? 'fst' : 'hnd']; const m = MOCHI[this.mo]; if (m) p.push(...(m.add || [])); if (a.add) p.push(...a.add); if (this.add) p.push(...this.add); return [...new Set(p)].map(k => PT[k]).filter(Boolean); }
}
export class Hito {
  // max=人数の上限 light=灯りの差しかえ lite=軽い絵 srgb=そのまま画面の色で出す low=影に使う、かるい形も作る(H.low) kage=足もとのやわらかいかげ（はじめは出る。0 で出さない） cold=寒い時の服（0/1）
  // lods=[いちばん細かい人の数, 細かい人の数, ふつうの人の数] px=[その境の、画面での背の高さ] tri=三角形の予算 near=[a,b] カメラから a m より近い人を消し、b m より離れたら出す extra=形を足す関数
  constructor(o = {}) { this.o = { mx: o.max ?? 120, light: o.light || LIGHT0, lite: !!o.lite, srgb: !!o.srgb, shared: o.shared || {}, extra: o.extra || null, low: !!o.low, kage: o.kage ?? 1, cold: o.cold || 0, lods: o.lods || [3, 8, 60], px: o.px || [230, 96, 44, 24], tri: o.tri || 170e3, near: o.near || null, spread: o.spread ?? 1, wide: o.wide || 0 }; const mx = this.o.mx; this.rig = new Rig(mx); this.list = []; this.free = Array.from({ length: mx }, (_, i) => mx - 1 - i); this.group = new THREE.Group(); this.t = 0; this.tk = 9; this.fr = 0; this.jobs = new Map(); this.key = ''; this.ok = false; this.wantBuild = true; if (o.auto ?? true) this.ready = new Promise(r => { const g = this.prep(), go = () => { const t0 = performance.now(); let d; do { d = g.next().done; } while (!d && performance.now() - t0 < 9); d ? r(this) : setTimeout(go, 0); }; setTimeout(go, 0); }); }
  *prep() {
    const o = this.o; if (!ARR) { ARR = { data: new Uint8Array(256 * 256 * 4 * 32), done: false }; const G = people((i, d) => ARR.data.set(d, i * 262144)); while (!G.next().done) yield; ARR.done = true; } while (!ARR.done) yield;
    const tex = this.arr = new THREE.DataArrayTexture(ARR.data, 256, 256, 32); tex.format = THREE.RGBAFormat; tex.wrapS = tex.wrapT = THREE.RepeatWrapping; tex.minFilter = THREE.LinearMipmapLinearFilter; tex.magFilter = THREE.LinearFilter; tex.generateMipmaps = true; tex.anisotropy = o.lite ? 1 : 4; tex.needsUpdate = true; yield;
    const src = this.src = {}, S = o.extra ? {} : (SRC ||= {}); for (const q of [...(o.lite ? [1, 0, -1] : [2, 1, 0, -1]), -2]) { if (S[q] === 0) while (S[q] === 0) yield; if (!S[q]) { S[q] = 0; const G = bodySrc(q, o.extra); let r; do { r = G.next(); yield; } while (!r.done); S[q] = r.value; } src[q] = S[q]; } if (o.lite) src[2] = src[1];
    const M = this.M = hitoMats({ pose: this.rig.tex, arr: tex, light: o.light, lite: o.lite, srgb: o.srgb, shared: o.shared }); this.U = M.U; const mesh = (m, f, ro) => { const x = new THREE.Mesh(f.g || f, m); x.frustumCulled = false; x.matrixAutoUpdate = false; x.renderOrder = ro; return x; };
    this.fb = new Flock(); this.fu = new Flock(6000, 24000); this.body = mesh(M.body, this.fb, 0); this.body.castShadow = true; this.body.customDepthMaterial = M.packed; this.usui = mesh(M.usui, this.fu, 1); this.usui.visible = false; this.group.add(this.body, this.usui); if (o.low) { this.fl = new Flock(24000, 90000); this.low = mesh(M.depth, this.fl, 0); }
    if (o.kage) { const g = this.kg = new THREE.InstancedBufferGeometry(), P = [], I = []; for (let k = 0; k < 4; k++) { P.push(-1, -1, k, 1, -1, k, 1, 1, k, -1, 1, k); I.push(k * 4, k * 4 + 1, k * 4 + 2, k * 4, k * 4 + 2, k * 4 + 3); } g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(P), 3)); g.setIndex(I); g.setAttribute('aI', new THREE.InstancedBufferAttribute(Float32Array.from({ length: o.mx }, (_, i) => i), 1)); g.instanceCount = o.mx; this.kage = mesh(M.kage, g, 5); this.group.add(this.kage); } this.ok = true;
  }
  add(o = {}) { if (!this.free.length) return null; const p = new Person(this, this.free.shift(), o); this.list.push(p); this.wantBuild = true; return p; }
  remove(p) { if (!p?.alive) return; p.alive = false; this.rig.hide(p.row); this.rig.tex.needsUpdate = true; this.free.push(p.row); const i = this.list.indexOf(p); if (i >= 0) this.list.splice(i, 1); this.wantBuild = true; }
  clear() { for (const p of [...this.list]) this.remove(p); }
  // はじめから入っている灯り（LIGHT0）を使う時：key=向き keyC=色 sky・gnd=上と下からの光 fog=[r,g,b,こさ] kage=[r,g,b,こさ] 足もとのかげ
  light({ key, keyC, sky, gnd, fog, kage } = {}) { const U = this.U, s = (n, v) => v && U[n] && U[n].value.fromArray(v); s('uHKey', key); s('uHKeyC', keyC); s('uHSky', sky); s('uHGnd', gnd); s('uHFog', fog); s('uKage', kage); return this; }
  // 毎コマ。dt=すすんだ秒数（0 なら止まった絵） view={ cam:目の場所, fov:たての画角(度), h:画面の高さ(px) }
  // cone={x,z,a,b}＝カメラの向きと、写る左右のはば（写らない人に細かい形を使わない） dir={x,z}＝カメラの向き（まん中に来た人は、遠めから消す） crop=(人, いま出ているか)=>true でうすくして消す
  tick(dt, { cam = null, fov = 40, h = 600, every = 0, dir = null, soft = 0, cone = null, crop = null } = {}) {
    if (!this.ok) return; this.t += dt; this.tk += dt || .02; const U = this.U; U.uT.value = this.t; if (cam) U.uCam.value.copy(cam); const f = h / 2 / Math.tan(fov * PI / 360), R = this.rig, o = this.o; let mv = 0; this.fr++;
    for (const p of [...this.list]) {
      const a = ACT[p.act] || ACT.stand, k = dt || 9, f0 = p.fade * (p.cf ?? 1) > .995; p.fade = ease(p.fade, p.want, k / (this.fs || .7)); if (p.fade <= 0 && p.want <= 0) { R.hide(p.row); if (p.onout) p.onout(p); mv = 1; continue; }
      // 画面での大きさ。小さく写る人は、2〜3コマに1回だけ計算する
      if (cam) { const dx = p.x - cam.x, dy = p.y + .9 - cam.y, dz = p.z - cam.z; p.hp = p.L.s * 1.72 * f / max(.5, hypot(dx, dy, dz)); if (cone) { const w = dx * cone.x + dz * cone.z, u = dz * cone.x - dx * cone.z; if (w < -.3 || u < cone.a * w - .8 || u > cone.b * w + .8) p.hp *= .10; }
        if (o.near) { const w = dir ? 1 + .42 * clamp(((dx * dir.x + dz * dir.z) / (hypot(dx, dz) || 1) - .93) / .05) : 1, on = (p.cf ?? 1) > .5, c0 = p.cf; p.cf = ease(p.cf ?? 1, hypot(dx, dy, dz) > o.near[on ? 0 : 1] * w && !(crop && crop(p, on)) ? 1 : 0, k / .45); if ((c0 === 0) !== (p.cf === 0)) this.wantBuild = true; } }
      if (f0 !== p.fade * (p.cf ?? 1) > .995) this.wantBuild = true; const n = every || (!dt || p.dirty || p.tb < 1 ? 1 : p.hp < 34 ? 3 : p.hp < 84 ? 2 : 1); p.sk = (p.sk || 0) + dt; if (n > 1 && (p.row + this.fr) % n) continue; const st = p.sk * p.rate; p.sk = 0;
      p.t += st; p.at += st; const L = p.L, s = L.s, wk = p.act === 'walk', sp = p.sp || (p.act === 'run' ? 2.45 : wk ? .95 * (L.st || 1) + .15 : 0); p.spd = sp; p.cyc = p.act === 'run' ? sp / (RUN_L * s) : sp / (WALK_L * (L.st || 1) * s); if (wk) p.roll += sp * st; const Q = reset(p.Q); a.f(Q, p.t, p); if (p.yaw && p.act !== 'kai') Q.h[1] += p.yaw; if (L.bend && !a.seat) { Q.c[0] += L.bend; Q.h[0] -= L.bend * .8; }
      p.tb = min(1, p.tb + (dt ? st || dt : 9) / .5); if (p.tb < 1) { const e = p.tb * p.tb * (3 - 2 * p.tb); blend(p.F, Q, e, p.P); } else copyPose(Q, p.P);
      R.write(p.row, p.P, p.x, p.y, p.z, p.ry, s, L.hs, L.wt, L.wl, L.tm, L.sw2, L.hw); const F = faceOf(L, p.mood ?? a.face ?? (p.nemu > .5 ? 'nemu' : null), p.t, p.ph, p.Fc), A = p.A, E = p.E; A[0] = p.fade * (p.cf ?? 1); A[1] = L.bw; A[2] = L.beard; A[3] = p.glow || 0; E[0] = L.pat; E[1] = L.where; E[2] = F[4]; E[3] = F[5]; R.meta(p.row, A, F, E); R.foot(p.row, p.x, p.y, p.z, p.ph); p.head = p.head || [0, 0, 0]; p.hand = p.hand || [0, 0, 0]; for (let i = 0; i < 3; i++) { p.head[i] = R.head[i]; p.hand[i] = R.handL[i]; } mv = 1;
    }
    if (mv) R.tex.needsUpdate = true; const all = !o.spread || soft < 0 || !dt && !soft; if (all) { if (this.wantBuild || this.tk > .34 || soft < 0) { this.tk = 0; this._lod(); } while (this.step(1e9)); } else if (this.jobs.size) this.step(); else if (this.tk > .34 || this.wantBuild && this.tk > .08) { this.tk = 0; this._lod(); this.step(); }
  }
  // 近くの人ほど細かい形に。三角形の予算 tri を、近い人から順に使い、足りない時は、遠い人から軽い形にする
  _lod() {
    const o = this.o, L = this.list.filter(p => (p.fade > 0 || p.want > 0) && p.cf !== 0).sort((a, b) => (b.hp || 0) - (a.hp || 0)), X = o.px, N = o.lods, lo = -2; let n2 = 0, n1 = 0, n0 = 0, key = '', ns = L.length, bl = o.tri;
    for (const p of L) { const h = (p.hp || 100) * (p.lod === 2 ? 1.12 : p.lod === 1 ? 1.06 : 1), us = p.fade * (p.cf ?? 1) < .995; let l = h > X[0] && n2 < N[0] ? 2 : h > X[1] && n1 < N[1] ? 1 : h > X[2] && n0 < (N[2] ?? 1e9) ? 0 : h > (X[3] || 0) ? -1 : lo; if (o.lite && l === 2) l = 1; const c = bl - --ns * TR[lo]; while (l > lo && TR[l] > c) l--; bl -= TR[l]; if (l === 2) n2++; else if (l === 1) n1++; else if (!l) n0++; if (l !== p.lod) { p.lod = l; p.dirty = true; } if (p.dirty) p.pp = p.parts(); p.us = us; key += p.row + ':' + p.lod + (us ? 'u' : '') + ','; }
    const d = L.some(p => p.dirty); this.wantBuild = false; if (key === this.key && !d) return; this.key = key; for (const p of L) p.dirty = false; const S = this.src;
    const J = this.jobs, put = function* (F, Q, m) { yield* F.make(Q); if (F.fresh) { m.geometry = F.g; F.fresh = 0; F.old?.dispose(); F.old = null; } m.visible = Q.length > 0; }, of = (f, q) => L.filter(p => p.alive && f(p)).map(p => ({ row: p.row, src: S[q(p)], pt: p.pp }));
    J.set('b', () => put(this.fb, of(p => !p.us, p => p.lod), this.body)); J.set('u', () => put(this.fu, of(p => p.us, p => p.lod), this.usui)); if (this.low) J.set('l', () => put(this.fl, of(p => !p.us, p => max(-2, min(p.lod - 1, -1))), this.low));
  }
  // のこっている仕事を、ms ミリ秒くらいずつする。まだあれば true
  step(ms = 5) { const J = this.jobs, t0 = performance.now(); for (const [k, f] of J) { const g = typeof f === 'function' ? f() : f; J.set(k, g); for (;;) { if (g.next().done) { J.delete(k); break; } if (performance.now() - t0 > ms) return true; } break; } return J.size > 0; }
  get tris() { return (this.fb?.tris || 0) + (this.fu?.tris || 0); }
  // 絵のつながりが切れて、もどった時
  restore() { if (this.arr) this.arr.needsUpdate = true; this.rig.tex.needsUpdate = true; }
  dispose() { this.clear(); this.jobs.clear(); for (const f of [this.fb, this.fu, this.fl]) f?.g.dispose(); this.kg?.dispose(); this.arr?.dispose(); this.rig.tex.dispose(); if (this.M) for (const k of ['body', 'usui', 'kage', 'depth', 'packed']) this.M[k].dispose(); this.ok = false; }
}
