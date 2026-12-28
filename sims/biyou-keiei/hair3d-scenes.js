// 髪の3D：頭の11場面の動き。どれも「進みぐあい p（0〜1）」だけで形が決まる
import { THREE } from './hair3d-gl.js';
import { sin, cos, min, max, abs, sqrt, PI, TAU, hypot, floor, round, exp, pow, atan2, cl, mix, sm, rng, lin, v3 } from './hair3d-props.js';
import * as T from './hair3d-tools.js';
import { rodSpots, wind, updo, BUN, fold, cutAt, lift } from './hair3d-forms.js';
/* 髪型（流し方と、房の作り） */
const PF = [[.12, 1], [-.36, .90], [-.84, 1.0], [-1.30, .86], [-1.75, .60]], PM = [[.12, 1.02], [-.40, .98], [-.78, 1.03], [-1.12, .80], [-1.3, .62]];
const PB = [[.12, 1.03], [-.22, 1.04], [-.62, .84]];
const LONG = { comb: { end: -1.66, vol: .15, jag: .05, prof: PF, sweep: .62 }, weave: { clump: .45, wave: .020, wl: 1.25, frizz: .005, fly: .018, thick: .055 } };
const SILK = { comb: { end: -1.68, vol: .125, jag: .015, prof: PF, sweep: .62 }, weave: { clump: .30, wave: .008, wl: 1.4, frizz: .0025, fly: .004, thick: .045, tip: .30 } };
const DRY = { comb: { end: -1.60, vol: .21, jag: .16, prof: PF, sweep: .62 }, weave: { clump: .30, wave: .060, wl: .96, frizz: .017, fly: .13, thick: .095, tip: .2 } };
const WAVY = { comb: { end: -1.58, vol: .22, jag: .10, prof: PF, sweep: .62 }, weave: { clump: .52, wave: .092, wl: .84, frizz: .022, fly: .10, thick: .10, tip: .35 } };
const MID = { comb: { end: -1.14, vol: .165, jag: .035, prof: PM, sweep: .62, tuck: .8 }, weave: { clump: .42, wave: .016, wl: 1.1, frizz: .004, fly: .015, thick: .055 } };
/* 色見本の色 → 髪に使う色（光で明るくなるぶん、深くしておく） */
const HC = h => lin(h).map(v => pow(v, 1.12) * .72);
/* 何回かに分けて、上から下へ塗る動き：x＝進み（0〜1）、j＝何回め、s＝その回の進み、up＝次へ移る時に浮かせる量 */
function strokes(q, n, duty = .80) { q = cl(q) * n; const j = min(n - 1, floor(q)), f = q - j, s = cl(f / duty), e = s * s * (3 - 2 * s) * .35 + s * .65, b = f > duty ? (f - duty) / (1 - duty) : 0; return { j, s: e, x: (j + e) / n, b, up: b ? sin(PI * b) : 0 }; }
const Y0 = 1.15, YH = 2.8, hOf = y => (Y0 - y) / YH, near = (a, A) => { let b = 0, d = 9; A.forEach((x, i) => { const e = abs(atan2(sin(a - x), cos(a - x))); if (e < d) { d = e; b = i; } }); return b; };
/* 道具を、髪の表面にそって上から下へ動かす */
function ride(w, m, sh, A, st, ya, yb, off, tilt = 0, sc = 1, vis = 1) { const at = (i, s) => w.surf(sh, A[i], mix(ya, yb, s), off); let q = at(st.j, st.s); if (st.b && st.j < A.length - 1) { const b = at(st.j + 1, 0), k = sm(0, 1, st.b); q = { p: v3.add(v3.mix(q.p, b.p, k), v3.nrm(v3.mix(q.n, b.n, k)), st.up * .55), n: v3.nrm(v3.mix(q.n, b.n, k)), t: v3.nrm(v3.mix(q.t, b.t, k)) }; } const up = v3.nrm(v3.add(v3.sub([0, 0, 0], q.t), q.n, tilt)); w.put(m, v3.add(q.p, v3.nrm(v3.add(q.n, up, .5)), (1 - vis) * 2.6), up, q.n, sc, vis > .01); return q; }

const BL = l => { const S = [[.0085, .0055, .0050], [.050, .016, .0078], [.200, .052, .014], [.470, .175, .036], [.560, .290, .075], [.610, .395, .150], [.640, .460, .225]], i = min(5, floor(cl(l, 0, 6))), t = sm(0, 1, cl(l, 0, 6) - i); return v3.mix(S[i], S[i + 1], t); };
export const SC = {
  /* カット：くしで束を引き出して切る → 線をそろえて、ぐるりと切る → 毛先がそろったボブ */
  cut: {
    D: 10.5, aria: '髪を切る場面。くしで持ち上げ、はさみで切ると、毛先がそろう', T1: 2.35, T2: 3.55, DT: .86,
    LN: [.35, 1.25, 2.12, TAU - 2.12, TAU - 1.25, TAU - .35],
    yaw(p, t = p * 10.5) { const q = (t - this.T2) / this.DT; if (q <= 0) return 2.55; const j = min(5, floor(q)), f = min(1, q - j), A = [-.59, ...this.LN]; return PI + mix(A[j], A[j + 1], sm(0, j === 3 ? .70 : .60, f)) - .50 * sm(8.9, 10.5, t); },
    cam(p, t) { const v = sm(.2, 1.2, t) * (1 - sm(2.9, 3.7, t)); return [-.75 * v, -.16, 3.7, .09, mix(2.9, 4.20, v)]; },
    *pre(w) { const a = yield* w.shapeG('longK', { ...LONG, keep: 1 }), a0 = this.a0 = 2.55 - PI + 1.18; yield; const c = yield* w.shapeG('cutL', LONG, lift(a0, .30, a)); yield; const bob = yield* w.shapeG('bob', { comb: { end: -.60, vol: .17, jag: .01, prof: PB, sweep: .62, tuck: .9 }, weave: { ...MID.weave, fly: .008 }, keep: 1 }); yield; const cu = this.cu ||= cutAt(a, -.63, .012), b = yield* w.shapeG('cutB', LONG, fold(cu, bob)); return { a, b, c, cu }; },
    init(w, o) {
      const { a, b, c, cu } = w.pre(this); w.use(a, b, c); w.u.uS.value.z = 1; const on = c.ex.on, cc = c.ex.cl, ln = this.LN;
      w.attrs(a, (i, t) => { const j = near(t, ln), d = atan2(sin(t - ln[j]), cos(t - ln[j])); return [cu[i], this.T2 + this.DT * (j + .80) + .05 * (d + .5), on[i] ? 0 : 9, on[i] ? cc[i] : -c.ex.nb[i]]; }); w.set('uK3', this.T1, 1, 0, 0); w.set('uC1', 0, 0, 0, .25); w.col('#000'); const h = HC(o.color || '#4a2c22'); w.set('uCa', ...h); w.set('uCb', ...h); w.hc.uHc.value.set(...h); w.look1([.90, .5, .62, 1.25], [.97, .5, .64, 1.2]); w.set('uK2', 1.12, 4.2, .34, .6); w.bits.visible = true; this.sc = w.shears(); this.cb = w.wtool('comb', () => T.comb());
    },
    frame(w, p, t) {
      const T1 = this.T1, T2 = this.T2, DT = this.DT, a0 = this.a0; const up = sm(.45, 1.75, t), rl = t - T1 - .42, L = rl < 0 ? up : exp(-rl * 3.2) * cos(rl * 6.2); w.set('uLt', abs(L) < .002 ? 0 : L, 0, 0, 0); w.set('uF1', sm(8.7, 10.0, t) * 1.25, 1, 0, 0); const q = sm(T2 + .5, T2 + DT * 6, t); w.aw(1 - q, q, 0);
      if (t < T2 - .25) { const N = w.out([sin(a0), 0, -cos(a0)]), v = sm(.15, .5, t) * (1 - sm(T1 + .30, T1 + .62, t)), r = mix(.95, 1.80, up), ax = [0, 0, -.08], ce = w.out(ax); w.put(this.cb, [ce[0] + N[0] * r, .56 + (1 - v) * .8, ce[2] + N[2] * r + .02], v3.nrm([-N[0] * .62 + .0, 0, .78]), v3.nrm([N[0] * .78, 0, .62]), .92, v > .01); const iv = sm(T1 - .85, T1 - .30, t), ow = sm(T1 + .22, T1 + .85, t); let th = mix(.05, .36, sm(T1 - .70, T1 - .28, t)); if (t > T1 - .09) th = mix(.36, -.01, cl((t - T1 + .09) / .09) ** 2); const sx = ce[0] + N[0] * 2.08 - ow * .5; this.sc.pose([sx, mix(-1.55, -.16, iv) - ow * 1.7, ce[2] + N[2] * 2.08 + .12], [.06, 1, -.02], [.12, 0, 1], th, iv > .001 && ow < .999 ? .70 : 0); }
      else { const q = (t - T2) / DT, j = min(5, floor(max(q, 0))), f = q - j, on = sm(-.25, .05, q) * (1 - sm(6.0, 6.35, q)); let th = q < 0 ? .3 : mix(.02, .34, sm(.0, .45, f)); if (f > .72 && q < 6) th = mix(.34, -.01, cl((f - .72) / .08) ** 2); const sl = .22 * sm(.80, 1, f) * (q < 6 ? 1 : 0) + .22 * (1 - sm(0, .4, f)) * (j ? 1 : 0), y = -.63; const sd = q < 3.12 ? 1 : -1, tr = j === 3 ? 1.6 * (1 - sm(.12, .42, f)) + 1.6 * 0 : 0, tl = j === 2 ? 1.8 * sm(.88, 1, f) : 0; this.sc.pose([(.98 + sl + tr + tl + (1 - on) * 2.4) * sd, y - .02 + (1 - on) * -.4, 1.10], [-sd, .015, -.12], [-.05 * sd, .10, 1], th, on > .001 ? .78 : 0); const cy = mix(.42, -.40, sm(.10, .60, f)) , cv = on * (q < 5.98 ? 1 : 0) * (1 - (j === 2 ? sm(.86, 1, f) : j === 3 ? 1 - sm(.30, .52, f) : 0)); w.put(this.cb, [.30 * sd + .7 * (1 - cv) * sd, cy, 1.03 + .5 * (1 - cv) + .20 * (1 - sm(.0, .15, f)) + .1 * sm(.85, 1, f)], v3.nrm([0, .42, .9]), v3.nrm([0, .9, -.42]), 1.05, cv > .01); }
    },
  },
  /* パーマ：まっすぐ → ロッドに巻く → ほどくと、くるくる */
  perm: {
    D: 10.5, seg: 43, nmax: .86, aria: 'パーマの場面。ロッドに巻いて、ほどくと、くるくるになる', yaw: p => 2.74 - .62 * sm(.84, 1, p), cam: p => [-.17 * sm(.6, .9, p), mix(-.06, -.02, p), mix(3.05, 3.3, sm(.6, .9, p)), .14, mix(2.5, 3.0, sm(.6, .9, p))],
    *pre(w) { const S = this.S = w.spots ||= rodSpots(w.H), cb = { ...MID.comb, end: -1.02, tuck: .3 }, a = yield* w.shapeG('pA', { K: 44, comb: cb, weave: MID.weave }); yield; const b = yield* w.shapeG('pB', { K: 44, comb: cb, occ: .55 }, wind(w.H, S)); yield; const c = yield* w.shapeG('pC', { K: 44, comb: { end: -.92, vol: .25, jag: .06, prof: PM, sweep: .62 }, weave: { big: 190, clump: .86, wave: .03, wl: .9, curl: .098, cl: .56, cs: .07, frizz: .005, fly: .035, thick: .11, tip: .62, from: .05, to: .42 } }); return { a, b, c }; },
    init(w, o) {
      const { a, b, c } = w.pre(this), S = this.S; w.use(a, b, c); const own = b.ex.own; w.attrs(c, i => [1, 1e4, 9, S[own[i]].sh]); const h = HC(o.color || '#6b3d2a'); w.set('uCa', ...h); w.set('uCb', ...h); w.hc.uHc.value.set(...h); w.look1([.90, .5, .62, 1.2], [.86, .6, .62, 1.35]); w.u.uS.value.w = 1; w.set('uC1', -.30, 0, 1, .05); w.set('uC2', .10, 0, .8, .05);
      const m = this.m = w.inst('rods', () => T.rod([.92, .92, .92]), S.length), C = [[.62, .20, .34], [.80, .42, .20], [.40, .30, .62]]; S.forEach((s, i) => m.setColorAt(i, new THREE.Color(...C[s.r % 3]))); this.st = w.puffs();
    },
    frame(w, p, t) {
      const q1 = cl((p - .05) / .40), q2 = cl((p - .60) / .22), a = mix(-.42, 1.06, q1), b = mix(-.05, 1.35, q2); w.set('uF1', a, .26, 0, 0); w.set('uF2', p < .59 ? -1 : b, .42, 1, 0); w.aw(1 - q1, q1 * (1 - q2), q2); const M = new THREE.Matrix4(), X = new THREE.Vector3(), Y = new THREE.Vector3(), Z = new THREE.Vector3();
      this.S.forEach((s, i) => { const on = cl((a + .10 - s.sh) / .16), of = p < .59 ? 0 : cl((b - s.sh * .8 + .02) / .5), k = (on < 1 ? on * on * (3 - 2 * on) * (1 + .5 * sin(PI * on)) : 1) * (1 - sm(.55, 1, of)), d = of * of; X.set(...s.s); Y.set(...s.up); Z.set(...s.n); M.makeBasis(X, Y, Z).scale(new THREE.Vector3(max(k * s.L, 1e-4), max(k, 1e-4), max(k, 1e-4))).setPosition(s.c[0] + s.n[0] * (d * .9 + (1 - on) * .3), s.c[1] + s.n[1] * d * .4 + of * .10 - d * 1.3, s.c[2] + s.n[2] * (d * .9 + (1 - on) * .3)); this.m.setMatrixAt(i, M); }); this.m.instanceMatrix.needsUpdate = true; this.m.visible = q2 < 1 && q1 > 0; const v = sm(.44, .50, p) * (1 - sm(.60, .68, p)); const A = 2.74 - PI + .5 * sin(t * .9); this.st.go(w, [sin(A) * .7, .75, -cos(A) * .7], [sin(A) * .6, .6, -cos(A) * .6], v);
    },
  },
  /* カラー：刷毛で塗る → 流すと、つややかな色が出る */
  color: {
    D: 8.5, nmax: .88, aria: '髪を染める場面。刷毛で薬を塗ると、色が変わっていく', yaw: p => 2.78 - .55 * sm(.74, 1, p), cam: p => [0, -.08, mix(3.05, 3.2, sm(.7, 1, p)), .12],
    *pre(w) { return { a: yield* w.shapeG('mid', MID) }; },
    init(w, o) { const { a } = w.pre(this), n = this.n = 5; this.sh = a; w.use(a); this.A = w.lanes(n, 2.78); w.attrs(a, (i, t) => [1, 1e4, 9, near(t, this.A) / n]); const c = HC(o.color || '#b4552d'), k = HC(o.from || '#2b1b18'); w.set('uCa', ...k); w.set('uCb', ...c); this.k = k; this.c = c; w.look1([.84, .5, .62, 1.2], [.96, .55, .66, 1.35]); const cr = c.map((v, i) => mix(v * 1.15, [.80, .62, .60][i], .16)); w.set('uCr', ...cr, .94); w.u.uS.value.w = 1; w.set('uC1', 0, .82 / n * YH / 2.35, 1, .012); w.set('uC2', 0, .9, 0, .05); this.m = w.tool('brush', () => T.brush([.80, .46, .38])); },
    frame(w, p) { const st = strokes((p - .03) / .62, this.n), g = sm(.70, .92, p); w.set('uF1', p < .03 ? -.1 : st.x * 1.02 + .012, .030, 0, 0); w.set('uF2', mix(-.12, 1.25, g), .16, 0, 0); w.hc.uHc.value.set(...this.k.map((v, i) => mix(v, this.c[i], sm(.1, .6, p)))); const v = sm(0, .03, p) * (1 - sm(.65, .69, p)); ride(w, this.m, this.sh, this.A, st, .98, -1.14, .02, .35, 1.45, v); w.set('uEc', 1, .75, .55, 0); },
  },
  /* 白髪染め：根もとから毛先へ、白い毛がまわりの色になじむ */
  gray: {
    D: 8, nmax: .88, aria: '白髪を染める場面。白い毛が、まわりの色になじんでいく', yaw: p => 2.62 - .35 * sm(.7, 1, p), cam: p => [0, mix(.24, .10, sm(.6, .95, p)), mix(3.25, 3.0, sm(.6, .95, p)), mix(.52, .24, sm(.6, .95, p))],
    *pre(w) { return { a: yield* w.shapeG('gray', { comb: { ...MID.comb, end: -.92, vol: .18 }, weave: MID.weave }) }; },
    init(w, o) { const { a } = w.pre(this); this.sh = a; w.use(a); w.attrs(a, (i, t) => [1, 1e4, 9, cl(.5 + .5 * sin(t * 1.3 + .6)) * .30]); w.set('uCa', ...HC(o.from || '#3a2c29')); w.set('uCb', ...HC(o.color || '#3b2723')); w.hc.uHc.value.set(...HC('#4a3a36')); w.look1([.62, .55, .72, 1.1], [.95, .5, .66, 1.25]); w.set('uGr', o.rate ?? .38, 0, 0, 0); w.set('uC1', .62, 0, 1, .16); this.m = w.tool('brush', () => T.brush([.75, .55, .50])); },
    frame(w, p) { const q = cl((p - .10) / .62); w.set('uF1', mix(-.05, 1.35, q), .22, 0, 0); w.set('uEc', .85, .42, .30, .06 * sm(.05, .15, p) * (1 - sm(.7, .8, p))); const a = p * 8.5, v = sm(.02, .07, p) * (1 - sm(.55, .62, p)), z = mix(.46, -.62, cl((p - .06) / .46)), s = sin(a * 5.2), sd = s > 0 ? 1 : -1, x = .13 + sd * (.05 + .20 * abs(s)), y = .25 + sqrt(max(.05, 1 - (x / .90) ** 2 - ((z + .1) / 1.06) ** 2)) * .98 + .07, n = v3.nrm([x * 1.2, 1, (z + .1) * .8]), t = v3.nrm([sd, -.25, -.1]); void t; const hd = w.into([.55 + .16 * s, .62, .56]); w.put(this.m, v3.add([x, y, z], hd, (1 - v) * 2.4), hd, n, 1.15, v > .01); },
  },
  /* ブリーチ：黒 → 赤茶 → オレンジ → 黄 → 金。根もとから毛先へ、だんだん明るくなる */
  bleach: {
    D: 9, aria: '髪の色をぬく場面。黒から、赤茶、オレンジ、金色へ、だんだん明るくなる', yaw: p => 2.95 - .75 * sm(.0, 1, p), cam: () => [0, -.20, 3.55, .10],
    *pre(w) { const a = yield* w.shapeG('long', LONG); yield; return { a, b: yield* w.shapeG('dry2', { comb: { ...LONG.comb, vol: .17, jag: .08 }, weave: { ...LONG.weave, frizz: .012, fly: .05, wave: .030 } }) }; },
    init(w) { const { a, b } = w.pre(this); w.use(a, b); w.attrs(a); w.look1([.92, .5, .85, 1.05], [.66, .6, .92, 1.06]); },
    frame(w, p) { const q = cl((p - .04) / .90) * 6.0, f = floor(q), st = f + sm(.25, .95, q - f), L = mix(q, st, .55); w.set('uGr', L * 1.42, 2.5 * sm(0, .12, p) * (1 - .0 * p), .5, 1); w.set('uF1', sm(.3, 1, p), 1, 0, 0); w.hc.uHc.value.set(...BL(L * 1.42 - .2)); w.aw(1, 0, 0); },
  },
  /* ストレート：うねる髪を、アイロンが上から下へ。通ったあとは、まっすぐでつやつや */
  straight: {
    D: 9, aria: 'うねった髪を、アイロンでまっすぐにする場面', yaw: p => 2.80 - .55 * sm(.80, 1, p), cam: () => [0, -.22, 3.62, .10],
    *pre(w) { const a = yield* w.shapeG('wavy', WAVY); yield; return { a, b: yield* w.shapeG('silk', SILK) }; },
    init(w, o) { const { a, b } = w.pre(this), n = this.n = 5; this.sh = b; this.sa = a; w.use(a, b); this.A = w.lanes(n, 2.80, 1.12); w.attrs(b, (i, t) => [1, 1e4, 9, near(t, this.A) / n]); w.set('uCa', ...HC(o.color || '#4a2c22')); w.set('uCb', ...HC(o.color || '#4a2c22')); w.hc.uHc.value.set(...HC('#4a2c22')); w.look1([.52, .7, .7, 1.2], [.98, .42, .66, 1.25]); w.set('uC1', 0, .82 / n * YH / 2.85, 1, .0); this.m = w.tool('iron', () => T.iron()); this.st = w.puffs(); },
    frame(w, p) { const q = (p - .05) / .74, st = strokes(q, this.n, .80); w.set('uF1', p < .05 ? -.2 : st.x * 1.03 + .02, .05, 0, 0); const g = cl(q); w.aw(1 - g, g, 0); const v = sm(.01, .06, p) * (1 - sm(.79, .84, p)), r = ride(w, this.m, this.sh, this.A, st, .92, -1.62, -.02, .0, .84, v); this.st.go(w, r.p, r.n, v * (st.b ? .2 : 1) * (p > .05 ? 1 : 0)); w.set('uEc', 1, .55, .28, .05 * v); },
  },
  /* トリートメント：ぱさぱさの髪に、うるおいの輪がおりていく */
  treat: {
    D: 8, aria: 'ぱさついた髪が、うるおっていく場面', yaw: (p, t) => 2.72 - .70 * sm(.0, 1, p) + .34 * sin(p * 7) * sm(.70, .80, p) * (1 - sm(.93, 1, p)), cam: () => [0, -.20, 3.6, .10],
    *pre(w) { const a = yield* w.shapeG('dry', DRY); yield; return { a, b: yield* w.shapeG('silk', SILK) }; },
    init(w, o) { const { a, b } = w.pre(this); this.sh = b; this.sa = a; w.use(a, b); w.attrs(b, () => [1, 1e4, 9, 0]); const c = HC(o.color || '#5e3b2b'), d = c.map((v, i) => mix(v, [.26, .165, .100][i], .32)); w.set('uCa', ...d); w.set('uCb', ...c); w.hc.uHc.value.set(...c); w.look1([.22, .9, .85, 1.35], [1.0, .42, .62, 1.3]); w.set('uC1', 0, 1, 0, .10); this.r = w.ring(); },
    frame(w, p) { const q = cl((p - .08) / .64), y = mix(1.22, -1.72, q); w.set('uF1', p < .08 ? -.3 : hOf(y) + .06 + .30 * sm(.90, 1, q), .17, 0, 0); w.aw(1 - q, q, 0); const v = sm(.03, .10, p) * (1 - sm(.70, .77, p)); w.set('uEc', 1, .70, .36, .20 * v); this.r.go(w, this.sh, y, v); },
  },
  /* メンズ：のびた髪を、えり足からバリカンで刈り上げ、上は流して仕上げる */
  mens: {
    D: 9, seg: 11, copies: 3, far: .75, aria: '男の人の髪を切る場面。えり足から刈り上げて、上は流して仕上げる', T0: .7, DT: .92, yaw: p => 2.36 - .62 * sm(.70, 1, p), cam: p => [0, .10, mix(2.9, 3.0, p), mix(.06, .13, sm(.6, 1, p))],
    *pre(w) {
      const top = this.top = (y, z) => max(sm(.50, .82, y), sm(.42, .66, y) * sm(.1, .5, z)), Lt = r => { const y = r[1], b = y < .30 ? mix(.022, .085, sm(-.50, .30, y)) : y < .74 ? mix(.085, .23, sm(.30, .74, y)) : mix(.23, .34, sm(.74, 1.05, y)); return mix(b, .52, sm(.60, .92, y) * sm(-.10, .45, r[2])); }, LA = (r, hi, q) => mix(.44, .66, top(r[1], r[2])) * (.85 + .3 * q), wv = { clump: .50, wave: .030, wl: .55, frizz: .008, fly: .06, thick: .06, tip: .5 };
      const a = yield* w.shapeG('menA', { comb: { len: LA, vol: .15, sweep: .9, lift: .12, part: .26 }, weave: wv, keep: 1 }); yield; const s = yield* w.shapeG('menS', { comb: { len: r => Lt(r), vol: .07, sweep: 1.5, lift: .13, part: .40 }, weave: { ...wv, clump: .60, wave: .012, frizz: .004, fly: .02 }, keep: 1 }); yield; const RL = i => a.info[i * 4 + 3], cu = this.cu = new Float32Array(a.n), D = a.D; for (let i = 0; i < a.n; i++) cu[i] = cl(Lt([D[i * 128], D[i * 128 + 1], D[i * 128 + 2]]) / max(RL(i), .05), .03, 1); return { a, b: yield* w.shapeG('menB', { comb: { len: LA } }, fold(cu, s)), cu }; },
    init(w, o) {
      const { a, b, cu } = w.pre(this), n = this.n = 5, D = a.D, top = this.top; w.use(a, b); this.A = w.lanes(n, 2.36, 1.22);
      w.attrs(a, i => { const x = D[i * 128], y = D[i * 128 + 1], z = D[i * 128 + 2], j = near(atan2(x, -(z + .08)), this.A), tp = top(y, z) > .5; return [cu[i], tp ? 5.55 + .24 * floor(cl(.5 + .5 * (x * .70 + z * .70) / .72) * 3.99) + .05 * ((i * 7919) % 101) / 101 : this.T0 + this.DT * (j + .80 * cl((y + .60) / 1.22)), 9, 0]; }); const c = HC(o.color || '#2e211e'); w.set('uCa', ...c); w.set('uCb', ...c); w.hc.uHc.value.set(...c.map(v => v * 1.2)); w.look1([.60, .5, .80, 1.1], [.84, .5, .74, 1.2]); w.set('uG', .62, .30, .62, .19); w.set('uC1', 0, 0, 0, .2); w.set('uK2', .55, 7, .24, .5); w.set('uW', w.hw * (w.cp > 2 ? .68 : .9)); w.bits.visible = true; this.m = w.tool('clipper', () => T.clipper()); this.sc = w.shears(); this.cb = w.wtool('comb', () => T.comb());
    },
    frame(w, p, t) { const q = (t - this.T0) / this.DT, j = min(this.n - 1, floor(max(q, 0))), f = q - j, s = cl(f / .80), up = f > .80 && j < this.n - 1 ? (f - .80) / .20 : 0, H = w.H, at = (i, s) => { const a = this.A[i], y = mix(-.62, .66, s), e = Math.asin(cl((y - .25) / 1.0, -.95, .95)), d = [sin(a) * cos(e), sin(e), -cos(a) * cos(e)], h = H.hit(...d, [0, .25, -.08]), n = H.g(...h); return { p: v3.add(h, n, .035), n }; }; let g = at(j, s); if (up) { const b = at(j + 1, 0), k = sm(0, 1, up); g = { p: v3.add(v3.mix(g.p, b.p, k), g.n, .5 * sin(PI * up)), n: v3.nrm(v3.mix(g.n, b.n, k)) }; } const v = sm(.1, .6, t) * (1 - sm(5.2, 5.5, t)), u = v3.nrm(v3.sub([0, 1, 0], g.n, 0)); void u; w.put(this.m, v3.add(g.p, g.n, (1 - v) * .8), [0, 1, 0], g.n, .92, v > .01); w.hc.uFd.value = sm(.6, 4.6, t); w.set('uF1', sm(6.3, 7.7, t) * 1.2, 1, 0, 0); const k = sm(1, 6, t); w.aw(1 - k, k, 0); const on = sm(5.0, 5.42, t) * (1 - sm(6.42, 6.85, t)), qq = cl((t - 5.42) / .24, 0, 4), jj = min(3, floor(qq)), ff = qq - jj, X = mix(-.62, .66, sm(0, 1, qq / 4)), Y = 1.20 - .22 * X * X; this.sc.pose([X + .62 + (1 - on) * 2, Y + (1 - on) * .8, .62], [-1, .02, -.10], [-.05, -.35, 1], qq >= 4 ? 0 : ff > .5 ? mix(.30, 0, cl((ff - .5) / .28)) : mix(0, .30, ff * 2), on > .01 ? .56 : 0); w.put(this.cb, [X - .02, Y - .07 + (1 - on) * .8, .55], v3.nrm([.05, .5, .86]), v3.nrm([0, .86, -.5]), .72, on > .01); },
  },
  /* 結い上げ（成人式）：えり足から集めて、花の形に巻き、髪かざりを付ける */
  updo: {
    D: 10, seg: 39, aria: '成人式の結い上げの場面。髪をまとめて、花の髪かざりを付ける', yaw: (p) => 2.95 - .52 * sm(.35, 1, p), cam: p => [mix(0, -.04, p), mix(-.10, .12, sm(.1, .6, p)), mix(3.6, 2.75, sm(.15, .75, p)), .11],
    *pre(w) { const a = yield* w.shapeG('upA', { ...SILK, K: 40 }); yield; return { a, b: yield* w.shapeG('upB', { K: 40, comb: SILK.comb, occ: .8 }, updo(w.H)) }; },
    init(w, o) {
      const { a, b } = w.pre(this); w.use(a, b); const rp = b.ex.rope; w.attrs(a, i => [1, 1e4, 9, rp[i] > 1.5 ? 9 : rp[i]]); const c = HC(o.color || '#38221e'); w.set('uCa', ...c); w.set('uCb', ...c); w.hc.uHc.value.set(...c); w.look1([.95, .45, .66, 1.2], [.95, .5, .80, 1.15]); w.set('uC1', .22, 0, .75, .08); const B = BUN, bx = [1, 0, 0], by = v3.nrm(v3.cross(B.n, bx)), P = (u, v, h) => B.c.map((q, j) => q + bx[j] * u + by[j] * v + B.n[j] * h), sg = by[1] > 0 ? 1 : -1; this.P = P; this.sg = sg;
      const F = [['f1', [.80, .055, .085], [.86, .82, .76], .30, -.40, -.13, .12, 0, 1.0], ['f2', [.86, .78, .72], [.78, .16, .22], .23, -.36, .27, .10, .5, .9], ['f3', [.42, .10, .34], [.88, .62, .66], .19, -.16, -.40, .10, 1.1, .85], ['f4', [.86, .52, .20], [.92, .84, .70], .15, -.56, .10, -.02, 2.0, .9]]; this.F = F.map(([k, ca, cb, R, u, v, h, rot, s]) => { const m = w.tool(k, () => T.flower(ca, cb, R)); return { m, p: P(u, v * sg, h), n: v3.nrm(v3.add(v3.add(B.n, bx, u * 1.15), by, v * sg * .9)), rot }; });
      this.mz = w.tool('mizu', () => T.mizuhiki()); const R = rng(6), PL = this.pl = []; for (let i = 0; i < 17; i++) { const a = -2.5 + i * .31, r = .295 + .05 * R(); PL.push(P(cos(a) * r, sin(a) * r * sg, .118 - .02 * R())); } this.pe = w.inst('pearls', () => T.pearl(.030), 17 + 24); this.dg = w.inst('petals', () => T.flower([.84, .12, .16], [.90, .80, .74], .062, 5), 24);
    },
    frame(w, p, t) {
      const q = cl((p - .06) / .50); w.set('uF1', mix(-.10, 1.45, q), .34, 0, 0); w.aw(1 - q, q, 0); const pop = (t0, d = .55) => { const x = cl((t - t0) / d); return x <= 0 ? 0 : 1 + 2.0 * (x - 1) ** 3 + 1.0 * (x - 1) ** 2; }, M = new THREE.Matrix4(), T0 = 5.7;
      this.F.forEach((f, i) => { const k = pop(T0 + i * .42), up = [sin(f.rot) * .5, 1, 0]; w.put(f.m, v3.add(f.p, f.n, .5 * (1 - min(k, 1))), up, f.n, k, k > 0); }); const k = pop(T0 + .15); w.put(this.mz, v3.add(this.F[0].p, this.F[0].n, -.03), [.25, 1, 0], this.F[0].n, 1.25 * k, k > 0);
      let n = 0; this.pl.forEach((q, i) => { const k = pop(T0 + 1.5 + i * .05, .4); this.pe.setMatrixAt(n++, M.makeScale(max(k, 1e-4), max(k, 1e-4), max(k, 1e-4)).setPosition(...q)); }); const f = this.F[0], kd = pop(T0 + .9, .9), sw = this.sw = (this.sw || 0) * .9 + (w.u.uY.value.y) * .1; let d = 0; for (let s = 0; s < 4; s++) for (let j = 0; j < 6; j++) { const y = -(.16 + j * .088 + s * .012), a = sw * 2.4 + .05 * sin(w.t * 1.6 + s * .9), x = (s - 1.5) * .062; const P0 = [f.p[0] + f.n[0] * .05 + x, f.p[1] - .06 + y * kd * cos(a), f.p[2] + f.n[2] * .05 + y * sin(a) * .6 - .02]; M.makeRotationFromEuler(new THREE.Euler(0, atan2(f.n[0], f.n[2]), .4 * j)).scale(new THREE.Vector3(kd, kd, kd).multiplyScalar(1 - j * .05).max(new THREE.Vector3(1e-4, 1e-4, 1e-4))).setPosition(...P0); this.dg.setMatrixAt(d++, M); const e = kd * .55; this.pe.setMatrixAt(n++, M.makeScale(max(e, 1e-4), max(e, 1e-4), max(e, 1e-4)).setPosition(P0[0], P0[1] + .046, P0[2])); }
      this.pe.count = n; this.pe.instanceMatrix.needsUpdate = this.dg.instanceMatrix.needsUpdate = true; this.pe.visible = t > T0 + .9; this.dg.visible = kd > 0;
    },
  },
  /* ヘッドスパ：泡でつつみ、やわらかいブラシで、円をえがいてもみほぐす → 流すと、つやつや */
  spa: {
    D: 10, aria: 'シャンプーとヘッドスパの場面。泡でつつんで、もみほぐす', yaw: p => 2.70 - .55 * sm(.82, 1, p), cam: p => [0, mix(.02, -.10, sm(.8, 1, p)), mix(3.1, 3.5, sm(.8, 1, p)), mix(.24, .11, sm(.8, 1, p))],
    *pre(w) { const a = yield* w.shapeG('wet', { comb: { ...LONG.comb, end: -1.40, vol: .075, jag: .06 }, weave: { big: 260, clump: .66, wave: .018, frizz: .003, fly: .003, thick: .03, tip: .65 } }); yield; return { a, b: yield* w.shapeG('long', LONG) }; },
    init(w, o) { const { a, b } = w.pre(this); this.sh = a; w.use(a, b); w.attrs(a); const c = HC(o.color || '#4a2c22'); w.set('uCa', ...c.map(v => v * .45)); w.set('uCb', ...c); w.hc.uHc.value.set(...c.map(v => v * .5)); w.look1([.95, .4, .7, 1.1], [.98, .45, .62, 1.25]); this.fo = w.foam(a); this.so = w.soap(); this.m = w.tool('massager', () => T.massager()); w.set('uC1', 0, .3, 0, .1); },
    frame(w, p, t) { const gr = sm(.02, .22, p) * 1.05, dr = cl((p - .80) / .14) * 1.25, on = sm(.14, .22, p) * (1 - sm(.74, .80, p)); const c = t * 3.6, A = w.yaw - PI + .62 * sin(t * .62) + .20 * cos(c), Y = .74 + .17 * sin(t * .41 + 1) + .12 * sin(c), s = w.surf(this.sh, A, Y, .10), M = s.p; this.fo.go(w, gr, dr, M, on * .9); this.so.go(sm(.2, .35, p) * (1 - .6 * sm(.85, 1, p))); const ph = -.62 + .30 * sin(t * .62 + .5) + .10 * sin(c); w.put(this.m, v3.add(M, s.n, (1 - on) * 1.2 + .03 * sin(c * 2)), v3.nrm(v3.add(v3.add([0, 0, 0], [0, 1, 0], cos(ph)), s.s, -sin(ph))), s.n, .92, on > .01); w.set('uF1', p < .84 ? -.5 : mix(-.1, 1.5, cl((p - .84) / .13)), .3, 0, 0); },
  },
  /* 傷み：ぱさつき・切れ毛。拡大鏡で見ると、うろこがはがれ、毛先が裂けている */
  damage: {
    D: 9, aria: '傷んだ髪。ぱさつき、切れ毛、枝毛', yaw: p => 2.78 - .30 * sm(0, 1, p), cam: p => [mix(0, .13, sm(.42, .66, p)), mix(-.18, -.34, sm(.42, .66, p)), mix(3.6, 3.3, sm(.42, .66, p)), .10, mix(2.9, 3.12, sm(.42, .66, p))],
    *pre(w) { const a = yield* w.shapeG('silk', SILK); yield; return { a, b: yield* w.shapeG('dry', DRY) }; },
    init(w, o) { const { a, b } = w.pre(this); w.use(a, b); const R = rng(12); w.attrs(b, () => { const k = R(); return k < .34 ? [.36 + .55 * R(), 2.2 + 3.4 * R(), 9, 0] : [1, 1e4, 9, 0]; }); const c = HC(o.color || '#4a2c22'), d = c.map((v, i) => mix(v, [.26, .150, .080][i], .30)); w.set('uCa', ...c); w.set('uCb', ...d); w.hc.uHc.value.set(...c); w.look1([.94, .45, .62, 1.2], [.20, .95, .74, 1.42]); w.set('uC1', -.45, 0, 0, .55); w.set('uK2', 1.1, 6, .35, .5); w.bits.visible = true;
      let g = w.kit.lens; if (!g) { g = w.kit.lens = new THREE.Group(); const D = new THREE.Mesh(new THREE.CircleGeometry(.65, 56), std0(w, new THREE.MeshBasicMaterial({ vertexColors: true, transparent: true, opacity: .93 }))), q = D.geometry, n = q.attributes.position.count, C = new Float32Array(n * 3); for (let i = 0; i < n; i++) C.set(i ? [.020, .009, .019] : [.16, .075, .115], i * 3); q.setAttribute('color', new THREE.BufferAttribute(C, 3)); D.position.z = -.16; D.renderOrder = 16; const h = new THREE.Mesh(T.macro(1), w.pm), f = new THREE.Mesh(T.lens(), w.pm); h.position.set(-.02, .02, 0); h.rotation.set(.12, .4, .22); h.scale.setScalar(.86); for (const m of [h, f]) { m.renderOrder = 17; m.frustumCulled = false; } g.h = h; g.add(D, h, f); w.tools.add(g); } g.visible = false; this.g = g; },
    frame(w, p, t) { const q = cl((p - .06) / .46); w.set('uF1', mix(-.55, .75, q), .55, 0, 0); w.aw(1 - q, q, 0); const k = cl((p - .44) / .16), e = k <= 0 ? 0 : 1 + 1.7 * (k - 1) ** 3 + .7 * (k - 1) ** 2, P = w.v.asp < 1 ? [.50, -.62, 1.3] : [1.18, -.50, 1.25]; this.g.visible = k > 0; this.g.position.set(mix(2.6, P[0], e), mix(-1.6, P[1], e) + .012 * sin(w.t * 1.3), P[2]); this.g.scale.setScalar(max(.001, .92 * e) * (w.v.asp < 1 ? .74 : 1)); this.g.h.rotation.y = .4 + w.t * .35; },
  },
};
/* 拡大鏡の、うしろの丸い板 */
function std0(w, m) { return w.v.std({ vertexColors: true, transparent: true, opacity: .94 }, THREE.MeshBasicMaterial); }
