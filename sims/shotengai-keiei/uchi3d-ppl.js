// シャッターの向こう：人（あるじ・たずねて来た人・手伝いの人）。体としぐさは hito3d.js の部品を使う
import { PI, TAU, clamp, lerp, smooth, hash } from './uchi3d-core.js';
import { Hito, ACT } from './hito3d.js';
import { LIT, H as S } from './uchi3d-gl.js';
import { roofY } from './uchi3d-set.js';
const { F1, F2 } = S, wr = a => { a = (a + PI) % TAU; if (a < 0) a += TAU; return a - PI; }, S3 = (a, x, y, z) => { a[0] = x; a[1] = y; a[2] = z; };
// この部屋の光を、人にもあてる（通りの色つきの光・部屋の灯り・模型を見る灯り）
const GL = LIT.replace(/precision [^;]+;/g, '').replace('uniform vec3 uCam,', 'uniform vec3 ').replace('out vec4 oC;', '').replace(/float ign\(vec2 p\)\{[^}]*\}/, '').replace(/\bNL\b/g, '1') + `
void hLight(vec3 P,vec3 N,vec3 V,out vec3 d,out vec3 k,out vec3 kc){int r=room(P+vec3(0.,.02,0.));d=(dyn(P,N)+uRa[r]*.30)*1.06+pls(P,N);vec3 l=uRl[r]-P;float D=dot(l,l);k=l*inversesqrt(D);kc=uRc[r]*.8/(D+.30);
 if(uKeyC.r>.002){float nl=dot(N,uKey);vec3 c=uKeyC*gobo(P)*shadow(P+N*(uSR.y*(1.6-max(nl,0.)*.8))+uKey*.012);d+=c*max(nl*.92+.08,0.);if(dot(c,vec3(1.))>dot(kc,vec3(1.))){k=uKey;kc=c;}}}
vec3 hEnv(vec3 P,vec3 R,float ro){return refl(P,R,max(ro,.15));}
vec3 hOut(vec3 c,vec3 P){return fin(c).rgb;}
`;
// 足りないしぐさを足す：ふく（台の高さ .86）・しゃがんで作業
ACT.uFuku ||= { f(P, t, o) { ACT.shigoto.f(P, t, { ...o, v: 1 }); const a = t * 2.6 + o.ph * 7, s = Math.sin(a), c = Math.cos(a), h = o.v % 2 ? .36 : 0; P.pr[0] = .16 - h * .25; P.c[0] = .15 - h * .2; P.c[1] = .10 * s; P.h[0] = .34 - h * .6; S3(P.hr, .10 + .17 * s, .925 + h + h * .3 * c, .42 + .07 * c); S3(P.er, .9, -.5, -.5); S3(P.dr, -.35, -.1, 1); S3(P.hl, -.20, .93, .33); S3(P.el, -.9, -.5, -.5); S3(P.dl, .3, -.15, 1); } };
ACT.uTonk ||= { fist: 1, f(P, t, o) { ACT.shigoto.f(P, t, { ...o, v: 1 }); const u = (t * 1.7 + o.ph) % 1, k = u < .55 ? smooth(0, .55, u) : 1 - smooth(.55, .72, u); P.pr[0] = .10; P.c[0] = .10; P.h[0] = .16; S3(P.hr, .20, lerp(1.06, 1.42, k), lerp(.44, .26, k)); S3(P.er, 1, -.4, -.3); S3(P.dr, -.2, lerp(.1, .8, k), .9); S3(P.gr, -1, 0, 0); S3(P.hl, -.10, 1.08, .42); S3(P.el, -1, -.4, -.3); S3(P.dl, .2, .3, 1); } };
// 20センチのすきまから、ほおを床につけるようにして、のぞく（顔の高さ .15m）／その前で、しゃがんで目を合わせる
// すきまからのぞく：両手でシャッターのふちを持ち上げ、低くかがんで、顔だけ見せる（ゆかに手を投げ出さない＝はさまれた人に見せない）。o.eh＝ふちの高さ
ACT.uNozo = { f(P, t, o) { const a = Math.sin(t * .9 + o.ph * 5), y = (o.eh || .28) - .012, u = clamp((y - .27) / .42), z = -.58 + .06 * u; S3(P.p, .10, .36 + .20 * u, z); P.pr[0] = 1.75 - .30 * u; P.c[0] = .55; S3(P.fl, -.06, .06, z - .36); S3(P.fr, .23, .06, z - .36); S3(P.tl, 1.5, 0, 0); S3(P.tr, 1.5, 0, 0); S3(P.kn, .1, -.4, 1); S3(P.hl, -.18, y, .22); S3(P.el, -1, -.1, -.5); S3(P.dl, .1, .45, 1); S3(P.gl, 0, 1, -.3); S3(P.hr, .40, y, .22); S3(P.er, 1, -.1, -.5); S3(P.dr, -.1, .45, 1); S3(P.gr, 0, 1, -.3); P.h[0] = -2.2 + .30 * u + .03 * a; P.h[1] = 0; P.h[2] = .50 + .05 * a; } };
// 正座して、足もとの小さな物を見る（時計屋の6章）
ACT.uYuka = { f(P, t, o) { ACT.seiza.f(P, t, { ...o, v: 0 }); P.pr[0] = .16; P.c[0] = .24 + .015 * Math.sin(t * 1.2); P.h[0] = .26 + .05 * Math.sin(t * .5); P.h[1] = .20 * Math.sin(t * .33 + o.ph * 5); P.h[2] = -.06; } };
ACT.uKaga = { f(P, t, o) { const a = Math.sin(t * 1.1 + o.ph * 5), b = Math.sin(t * 2.6) * Math.max(0, Math.sin(t * .7)); S3(P.p, 0, .40, -.17); P.pr[0] = .50; P.c[0] = .34 + .02 * a; S3(P.fl, -.14, .085, .06); S3(P.fr, .14, .12, -.14); S3(P.tr, .55, .15, 0); S3(P.kn, .30, .25, 1); S3(P.hl, -.15, .50, .30); S3(P.el, -1, .1, -.3); S3(P.dl, .25, -.4, 1); S3(P.hr, .15, .52, .26); S3(P.er, 1, .1, -.3); S3(P.dr, -.25, -.4, 1); P.h[0] = -.42 + .10 * b; P.h[2] = -.30 + .04 * a; P.h[1] = 0; } };
const BL = Object.fromEntries(Array.from({ length: 28 }, (_, i) => [i, [0x6f9fe0, 0x9cc4f4, 0x4f7fc8, 0x86b0ec][i % 4]]));

export class Cast {
  constructor(v) { this.v = v; this.P = []; this.ev = []; this.t = 0; }
  *prep() {
    const v = this.v, H = this.H = new Hito({ max: 14, low: true, lite: v.lite, kage: 1, auto: false, lods: [4, 9, 14], px: [190, 80, 34, 18], tri: v.lite ? 24e3 : 86e3, light: { glsl: GL, uniforms: () => v.U }, shared: { uCam: v.U.uCam } }), g = H.prep(); while (!g.next().done) yield; const M = H.M; H.body.name = '人'; H.usui.name = 'うすい人'; H.kage.name = '足もと'; H.low.name = '人の影'; H.U.uKage.value.set(.03, .025, .03, .85);
    // 家のつぎ、うしろの景色の前に描く
    const c = v.sc.children, bg = c.indexOf(v.ms.bg); for (const m of [H.body, H.usui, H.kage]) { m.matrixWorldAutoUpdate = false; v.sc.add(m); } if (bg >= 0) { c.splice(bg, 1); c.push(v.ms.bg); } v.scS.add(H.low); H.low.visible = false; yield Promise.all([v._cmp(v.sc, v.cam), v._cmp(v.scS, v.lo)]).catch(() => { }); this.ok = 1;
  }
  add(o) { const p = this.H?.ok ? this.H.add(o) : null; if (!p) return null; p.hm = { x: o.x, y: o.y, z: o.z, ry: o.ry }; this.P.push(p); return p; }
  del(p) { if (!p) return; const i = this.P.indexOf(p); if (i >= 0) this.P.splice(i, 1); this.H.remove(p); }
  gone(p) { if (!p?.alive) return; p.want = 0; p.path = null; p.onout = () => this.del(p); }
  // 置きなおす
  set(M, st) { this.M = M || {}; this.k = ''; this.dress(st || this.v.st); }
  dress(st) {
    if (!this.ok) return; const M = this.M || {}, k = JSON.stringify([st.who, st.me, st.k, st.st, st.live, st.why, st.fix > .5, st.nm, st.bld]); if (k === this.k) return; this.k = k; for (const p of [...this.P]) this.del(p); this.ev = []; this.ow = this.me = this.tn = null; this.hp = []; this.gh = []; const open = st.st === 'open', o = M.ho, w = st.who;
    if (o && (st.live || o.y < 1)) { let act = o.act, v = o.v, z = o.z; if (act === 'kotatsu' && w.prop === 'neko') { act = 'agura'; v = 0; z -= .24; } else if (act === 'kotatsu' && w.prop === 'yunomi' && !v) { act = 'ocha'; v = 2; z -= .16; } this.ho = { ...o, act, v, z }; this.ow = this.add({ who: { ...w }, k: st.k, seed: 3 + st.nm.length * 7 + (w.age | 0), x: o.x, y: o.y, z, ry: o.ry, act, v, sh: o.sh, yaw: o.yaw || 0, mood: o.mood ?? null, ...(o.mochi !== undefined ? { mochi: o.mochi } : {}) }); }
    for (const e of M.ex || []) { const { ghost, ...q } = e, p = this.add({ ...q, fade: ghost ? .5 : 1, want: ghost ? .5 : 1, ...(ghost ? { style: { col: BL } } : {}) }); if (p && ghost) { p.gh = 1; this.gh.push(p); } }
    this.mx = open ? -1.35 : -1.02; this.me = this.add({ who: st.me, seed: 5, x: this.mx, y: 0, z: open ? 1.75 : 1.02, ry: PI - (open ? .35 : .10), act: 'stand', v: 0, mood: open ? 'smile' : null, mochi: '' });
    if (open) { this.tn = this.add({ who: 'aruji', k: st.k, seed: 11 + st.nm.length * 3, x: 1.72, y: 0, z: .62, ry: -.30, act: 'yobi', v: 0, mood: 'joy' }); this.add({ who: 'kin', seed: 21 + st.nm.length, x: .15, y: 0, z: 1.25, ry: PI + .25, act: 'look', v: 0 }); this.add({ who: 'ko', seed: 8, x: -.42, y: 0, z: 1.05, ry: PI - .2, act: 'look', v: 2 }); }
    this.mv = 2;
  }
  // t 秒あとに、する
  at_(t, f) { this.ev.push([this.t + t, f]); }
  walk(p, pts, sp = 1.25, end, o = {}) { if (!p) return; p.path = pts.map(q => q.slice()); p.end = end; p.set({ act: 'walk', sp, ...o }); }
  // ---- 出来事
  knock(ms) {
    const m = this.me, o = this.ow, q = ms / 2600, v = this.v; this.ev = []; if (m) { this.walk(m, [[this.mx, .45]], 1.6, () => { m.ry = PI; m.set({ act: 'knock', v: 0, sp: 0, again: 1 }); m.t = -m.ph * 2; }); this.at_(1.95 * q, () => m.set({ act: 'look', v: 1, mood: null })); }
    if (o && v.st.live && v.cu < .5) this.at_(1.35 * q, () => { o.path = null; Object.assign(o, { x: -.30, y: F2, z: -.62, ry: -.16 }); o.set({ act: 'look', v: 2, mood: 'wow', sp: 0, again: 1 }); this.pk = 1; });
  }
  out(n, ms) {
    const o = this.ow, m = this.me, v = this.v; this.ev = []; this.pk = 0; const s = ms / 2600, lo = n < .30; if (m) { this.walk(m, [lo ? [-.62, .74] : [this.mx, .62]], 1.4, () => { m.ry = lo ? 2.25 : PI - .5; m.set({ act: 'stand', sp: 0 }); }); this.at_((lo ? 1.15 : 1.5) * s, () => { m.path = null; m.ry = lo ? 2.25 : PI - .5; m.set(lo ? { act: 'uKaga', sp: 0, again: 1, mood: 'smile' } : { act: 'bow', v: 0, sp: 0, again: 1, mood: 'smile' }); }); } if (!o || !v.st.live && !(this.ho?.y < 1)) return; o.path = null;
    // 内がわから、シャッターを持ち上げる → 小さい時は床に顔をつけて、のぞく／大きい時は、おじぎ
    Object.assign(o, { x: .42, y: 0, z: -.13 - .42, ry: 0 }); o.set({ act: 'shut', shut: 0, sp: 0, again: 1, mood: null, mochi: '' }); this.lift = 1; if (lo) this.at_(1.30 * s, () => { this.lift = 0; o.ry = -.12; o.set({ act: 'uNozo', again: 1, mood: 'maji' }); o.tz = -.24; this.at_(1.1 * s, () => o.set({ mood: 'smile' })); }); else this.at_(1.95 * s, () => { this.lift = 0; o.set(n > .75 ? { act: 'bow', v: 0, again: 1, mood: 'smile' } : { act: 'look', v: 2, again: 1, mood: null }); });
  }
  home() { this.lift = this.pk = 0; this.ev = []; const o = this.ow, h = this.ho, m = this.me; if (o && h) { o.tz = undefined; o.path = null; if (Math.hypot(o.x - h.x, o.y - h.y, o.z - h.z) > .05) { o.fade = 0; o.want = 1; } Object.assign(o, { x: h.x, y: h.y, z: h.z, ry: h.ry }); o.set({ act: h.act, v: h.v, sh: h.sh, sp: 0, mood: h.mood ?? null, yaw: h.yaw || 0, again: 1, ...(h.mochi !== undefined ? { mochi: h.mochi } : {}) }); } if (m && this.v.st.st !== 'open') { m.path = null; m.ry = PI; m.set({ act: 'stand', v: 1, sp: 0, mood: null }); } }
  // 直す：みんなが来る
  work(kind, ms, M) {
    this.home(); const T = ms / 1000, me = this.me, o = this.ow, v = this.v, hel = (who, seed, x, z, ry, act, q = {}) => { const p = this.add({ who, seed, x, y: 0, z, ry, act, fade: 0, want: 1, mochi: '', ...q }); if (p) this.hp.push(p); return p; }, box = (p, a, b, t0, sp) => { if (!p) return; this.at_(t0, () => this.walk(p, a, sp, () => { p.set({ act: 'hako', sp: 0 }); this.v.dustAt(p.x, .5, p.z, 5, .7); this.at_(.28, () => this.walk(p, b, sp, () => this.gone(p), { mochi: 'hako' })); })); };
    if (kind === 'nimotsu') { const sp = 7.6 / T; box(me, [[-1.0, -1.0]], [[-1.1, 1.1], [-2.2, 1.9]], .1, sp); box(hel('hatara', 4, .5, 1.5, PI, 'walk'), [[.25, -.9], [.1, -2.0]], [[.1, .9], [1.2, 2.0]], .0, sp); box(hel('gaku', 9, 1.3, 1.9, PI, 'walk'), [[.9, -.6], [.95, -2.1]], [[.8, .9], [2.3, 1.7]], .25 * T / 5, sp); box(hel('kazo', 14, -.4, 2.2, PI, 'walk'), [[-.55, -1.2]], [[-.5, 1.1], [-1.6, 2.3]], .5 * T / 5, sp); box(hel('kin', 17, 2.1, 2.1, PI, 'walk'), [[1.5, -.7]], [[1.4, .9], [.4, 2.3]], .7 * T / 5, sp * .8); if (o && this.ho.y > 1) this.at_(T * .10, () => { Object.assign(o, { x: 1.9, y: F1, z: -4.95, ry: -.5 }); o.fade = 0; o.set({ act: 'point', v: 0, mood: 'smile', again: 1 }); }); }
    else if (kind === 'iriguchi') { const W = { style: { mochi: '' } }; hel('hatara', 6, -.98, -.95, -PI / 2, 'uTonk', W); hel('hatara', 23, -.95, -2.5, -PI / 2, 'uTonk', W); if (me) this.walk(me, [[.4, .3], [.35, -1.5]], 1.9, () => { me.ry = -1.9; me.set({ act: 'kami', sp: 0, mood: 'smile' }); }); }
    else if (kind === 'yane') { const b = v.st.bld, y = z => b === 0 || b === 3 ? roofY(b, z) + .17 : b === 4 ? 7.70 : 5.40, g = (s, x, z, r, a) => { const p = hel('hatara', s, x, z, r, a); if (p) p.y = p.hm.y = y(z); }; g(6, .55, -1.55, -1.2, 'uTonk'); g(23, -1.35, -2.75, 1.1, 'uTonk'); if (me) this.at_(.2, () => { me.ry = PI - .4; me.set({ act: 'point', v: 0, mood: 'smile' }); }); }
    else if (kind === 'soji') { hel('kin', 17, -.9, -1.5, -.8, 'sweep'); hel('gaku', 9, 1.2, -1.2, 2.2, 'sweep'); hel('kazo', 14, -.2, .9, .4, 'water'); if (me) this.walk(me, [[.1, -.4], [.2, -2.4]], 2, () => { me.ry = -2.2; me.set({ act: 'uFuku', sp: 0, mood: 'smile' }); }); for (let i = 0; i < 9; i++) this.at_(T * (.15 + i * .07), () => v.dustAt(-1.5 + 3 * hash(i, 1), .05, -.8 - 2.6 * hash(i, 2), 4, .8)); }
    else if (kind === 'kaki') { if (me) this.walk(me, [[-.5, .3], [-.35, -1.25]], 2, () => { me.ry = 1.0; me.set({ act: 'kami', sp: 0, mood: 'smile' }); }); this.at_(T * .30, () => this.gh.forEach(p => this.gone(p))); if (o) this.at_(T * .62, () => { const s = ['sit', 'kai', 'ocha'].includes(o.act); o.set(s ? { mood: 'joy', v: 0 } : { act: o.act, mood: 'joy' }); }); this.at_(T * .72, () => me?.set({ act: 'bow', v: 0, again: 1, mood: 'joy' })); }
    else if (kind === 'butsudan') { if (me) this.walk(me, [[.6, .2], [.55, -1.9]], 2.4, () => { me.ry = -2.2; me.set({ act: 'oga', v: 0, sp: 0 }); }); const a = hel('hatara', 6, -.35, -1.55, -2.3, 'oga'), b = hel('gaku', 9, -1.95, -1.75, 2.6, 'oga'); this.car = [a, b]; this.at_(T * .30, () => { a?.set({ act: 'walk', sp: .9 }); b?.set({ act: 'walk', sp: .9 }); this.follow = 1; }); this.at_(T * .92, () => { this.follow = 0; for (const p of this.car) p?.set({ act: 'bow', v: 2, sp: 0, again: 1 }); }); if (o) this.at_(T * .34, () => { o.set({ act: 'seiza', v: 0, mood: 'smile', again: 1 }); }); }
    for (let i = 0; i < 10; i++) this.at_(T * .90 + i * .05, () => v._p({ x: -2 + 4.2 * hash(i, 5), y: .5 + 1.6 * hash(i, 6), z: -.6 - 3.4 * hash(i, 7), s: .24, l: .8, sh: 3, c: [1, .92, .6], a: .9 }));
  }
  rest() { this.follow = 0; }
  // 新しい店が開いた：ひろい出して、おじぎ → 呼びこみ
  open() { const t = this.tn, m = this.me; if (t) { t.set({ act: 'bow', v: 0, again: 1 }); this.at_(3.4, () => t.set({ act: 'yobi', v: 0 })); } if (m) { m.set({ act: 'clap', mood: 'joy' }); this.at_(5, () => m.set({ act: 'stand', v: 0, mood: 'smile' })); } for (const p of this.P) if (![t, m, this.ow].includes(p)) { const h = { ...p.hm }; p.fade = 0; p.x = h.x + (h.x < 0 ? -2.6 : -3.4); p.z = h.z + .9; this.walk(p, [[h.x, h.z]], 1.15, () => { p.ry = h.ry; p.set({ act: 'look', sp: 0 }); }); } }
  tick(dt, sn, v) {
    if (!this.ok) return; this.t += dt; const H = this.H; let mv = 0; for (let i = 0; i < this.ev.length; i++) { const e = this.ev[i]; if (this.t >= e[0]) { this.ev.splice(i--, 1); e[1](); mv = 1; } }
    for (const p of this.P) { if (p.path) { mv = 1; const [x, z] = p.path[0], dx = x - p.x, dz = z - p.z, d = Math.hypot(dx, dz), s = p.sp * dt; p.ry += wr(Math.atan2(dx, dz) - p.ry) * Math.min(1, dt * 9); if (d <= s + .03) { p.x = x; p.z = z; p.path.shift(); if (!p.path.length) { p.path = null; const f = p.end; p.end = null; f?.(); } } else { p.x += dx / d * s; p.z += dz / d * s; } } if (p.tz !== undefined) { p.z += (p.tz - p.z) * Math.min(1, dt * 7); if (Math.abs(p.tz - p.z) < .004) p.tz = undefined; mv = 1; } if (p.tb < 1 || p.act === 'walk') mv = 1; }
    const o = this.ow; if (o) { o.eh = v.up * 2.24; if (this.lift) { o.k = clamp((v.up * 2.24 - .06) / 2.2); mv = 1; } if (this.ho?.wait && o.act === this.ho.act) o.yaw = .10 + .42 * Math.sin(this.t * .42) * smooth(.1, .8, Math.abs(Math.sin(this.t * .21))); if (this.pk) o.yaw = .12 * Math.sin(this.t * 1.3); }
    if (this.follow) { const q = v.U.uPt.value, id = this.M.alt, a = q[id * 2], pv = this.M.piv?.[id]; if (id && pv) { const X = pv[0] + a.x, Z = pv[2] + a.z, Y = Math.max(0, a.y - .42); this.car.forEach((p, i) => { if (!p) return; const dx = (i ? -.42 : .42), nx = X + dx, nz = Z + (i ? -.16 : .20); const mvx = nx - p.x, mvz = nz - p.z; if (Math.hypot(mvx, mvz) > .002) p.ry += wr(Math.atan2(mvx, mvz) - p.ry) * Math.min(1, dt * 5); p.x = lerp(p.x, nx, Math.min(1, dt * 6)); p.z = lerp(p.z, nz, Math.min(1, dt * 6)); p.y = Math.min(F2, Y); }); mv = 1; } }
    this.sd = (this.sd || 0) + dt; if (mv || this.mv || this.sd > (v.half ? 1 : .40) && !v.lite) { v.shD = 1; this.sd = 0; if (this.mv) this.mv--; } const c = v.cam; if (c) H.tick(sn ? 0 : dt, { cam: c.position, fov: c.fov, h: v.h, soft: sn || this.mv ? -1 : 0 }); H.low.visible = !!H.fl?.tris || H.low.visible;
  }
  // あるじの頭の場所（なければ、たずねて来た人）
  at() { const p = this.v.cu > .5 || this.v.up > .3 ? this.ow || this.me : this.me; return p?.head && p.head[1] > .05 ? p.head : null; }
  fx() { }
  free() { if (this.H?.ok) this.H.dispose(); }
}
