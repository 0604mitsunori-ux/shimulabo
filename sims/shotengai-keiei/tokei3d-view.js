// 時計屋とからくり時計の3D（本番）。使い方は tokei3d.js の頭に書いてある。描く流れ・光・人は、シャッターの向こう（uchi3d）と同じ物を使う
import { PI, TAU, V3, V4, clamp, lerp, smooth, hash, num, un } from './uchi3d-core.js';
import { Geo } from './uchi3d-geo.js';
import { AW, AH, FONT, TOK, TEXT, KS } from './uchi3d-e.js';
import { paintT } from './tokei3d-e.js';
import { dome } from './uchi3d-bake.js';
import { P } from './uchi3d-gl.js';
import { UchiView, TM as T0 } from './uchi3d-view.js';
import { Cast } from './uchi3d-ppl.js';
import { heya, mae, kane, OZ, BN, DK, bAt, KO, kAt } from './tokei3d-room.js';

export const SCENES = ['mise', 'asa', 'yonaka', 'dai', 'tokei', 'karakuri', 'auto'], AUTO = ch => ch === 2 ? 'yonaka' : ch === 5 ? 'tokei' : ch < 6 ? 'asa' : 'mise';   // auto＝章から場面を選ぶ
export const DEFAULTS = { ch: 0, scene: 'mise', dolls: [], me: 'na', deshi: 0, name: '時計店' };
const wait = ms => new Promise(r => setTimeout(r, ms)), now = () => performance.now(), n3 = a => { const l = Math.hypot(...a); return a.map(v => v / l); }, io = k => k < .5 ? 4 * k * k * k : 1 - Math.pow(-2 * k + 2, 3) / 2, hill = (a, b, c, d, x) => smooth(a, b, x) * (1 - smooth(c, d, x)), kind = s => s === 'dai' ? 'mise' : s === 'tokei' ? 'karakuri' : s;
// 場面ごとの光（欄の意味は uchi3d-view.js の TM と同じ。g2 机の灯り g3 天じょうの灯り g4 奥の部屋 g6 人形だなの灯り g7 奥のかべの灯り）
const MISE = { key: n3([-.35, .80, .55]), kc: [0, 0, 0], sky: [.22, .27, .35], gnd: [.17, .12, .09], st: [.44, .43, .46], g1: [.34, .43, .55], g2: [2.9, 2.0, 1.05], g3: [3.1, 2.2, 1.28], g4: [1.7, 1.15, .62], g5: [.34, .43, .56], g6: [2.5, 1.8, 1.06], g7: [2.0, 1.42, .82], ex: 1.05, gr: [.010, .006, .014, 1.10], bg: [[.070, .055, .10], [.30, .20, .20], [.34, .22, .15], [.24, .14, .05]], lamp: 1.4, dust: 1 };
const TMT = {
  mise: MISE, dai: MISE,
  asa: { ...T0.hiru, key: n3([-.66, .52, .54]), kc: [3.5, 2.7, 1.85], sky: [.56, .66, .80], gnd: [.27, .24, .21], g1: [.62, .74, .92], g3: [2.4, 1.75, 1.0], g7: [.10, .11, .12], bg: [[.16, .38, .58], [.62, .70, .74], [.5, .4, .3], [.2, .14, .06]] },
  yonaka: { ...T0.yoru, kc: [.09, .14, .28], sky: [.040, .062, .125], g1: [.050, .078, .16], g7: [1.35, 1.75, 2.4], g3: [2.4, 1.7, .95], ex: 1.10 },
  tokei: { ...T0.yu },
  karakuri: { ...T0.hiru, key: n3([-.30, .86, .42]), kc: [4.0, 3.45, 2.7], sky: [.56, .67, .80], st: [.55, .52, .48], g2: [2.6, 1.8, .95], g7: [.05, .05, .05], bg: [[.10, .44, .64], [.46, .72, .80], [.5, .4, .3], [.16, .12, .05]] }
};
const RLT = [[-.62, 2.06, -1.72 + OZ], [-.62, 2.02, -1.72 + OZ], [1.52, 1.4, -4.6 + OZ], [0, 4.2, -.8], [0, 6.5, -3], [-2.72, 4.6, 1.42]];
// 動く物の式：200〜 ふりこ・針・歯車・鐘（軸の場所は uv）／10〜51 木の人形（aN.w＝動く所の印。uDo＝シャッター・右うで・左うで・おじぎ）
const DOL = `in vec4 aN;in vec2 uv;uniform vec4 uDo[42],uTk;
vec2 rt(vec2 p,float a){float c=cos(a),s=sin(a);return vec2(c*p.x+s*p.y,-s*p.x+c*p.y);}
float hh(vec2 q){return fract(sin(dot(q,vec2(12.9898,78.233)))*43758.5453);}
float mek(inout vec3 p,inout vec3 n,int id){float a=0.,h=hh(uv),t=6.2831853;bool zx=(id<216&&id>=208)||(id>=216&&id<224&&(id&1)==1);
 if(id<216)a=uTk.z*.20*sin(uTime*t/(.62+.22*float((id-200)&7))+h*t);else if(id<218){float s=uTime+h*60.;a=(floor(s)+smoothstep(0.,.10,fract(s)))*t/60.;}else if(id<220)a=uTk.x*t;else if(id<222)a=uTk.x*t/12.;else if(id<224)a=(h>.5?1.:-1.)*(uTime*.7+uTk.x*9.);else if(id==224)a=uTk.w*t;else if(id==225)a=uTk.w*t/12.;else if(id==226)a=uTk.y*.42*sin(uTime*7.2);
 if(zx){vec2 d=rt(vec2(uv.x-p.z,p.y-uv.y),a),m=rt(vec2(-n.z,n.y),a);p.z=uv.x-d.x;p.y=uv.y+d.y;n.z=-m.x;n.y=m.y;}else{p.xy=uv+rt(p.xy-uv,a);n.xy=rt(n.xy,a);}return 0.;}
void dol(inout vec3 p,inout vec3 n,int id){vec4 d=uDo[id-10];vec3 o=uPt[id*2+1].xyz,q=p-o;float S=id<50?${DK.S.toFixed(3)}:1.78,w=aN.w;
 if(w>.9){float T=.190*S;q.y=T-(T-q.y)*(1.-d.x);}
 else if(w<.6){if(w>.1){float a=w<.35?d.z:d.y;vec2 e=rt(vec2(q.z,q.y-.093*S),-a);q.z=e.x;q.y=e.y+.093*S;n.zy=rt(n.zy,-a);float g=w<.35?1.:-1.,o_=g*.60*smoothstep(.5,1.9,a);vec2 m=rt(vec2(q.x-g*.0215*S,q.y-.093*S),o_);q.x=m.x+g*.0215*S;q.y=m.y+.093*S;n.xy=rt(n.xy,o_);}if(d.w<0.){q.y+=d.w*S;p=o+q;return;}float b=d.w*smoothstep(.046*S,.068*S,q.y);vec2 e=rt(vec2(q.z,q.y-.052*S),b);q.z=e.x;q.y=e.y+.052*S;n.zy=rt(n.zy,b);}
 p=o+q;}
`, HEAD = 'float part(inout vec3 p,inout vec3 n,int id){if(id==0)return 0.;', tr = s => s.replace(HEAD, DOL + HEAD + 'if(id>=200)return mek(p,n,id);if(id>=10&&id<52)dol(p,n,id);').replace('in vec3 position;in vec4 aN,aC,aM;in vec2 uv;', 'in vec3 position;in vec4 aC,aM;').replace(`id==${P.WL}?clamp(`, '(id==52||id==53)?clamp(');

class TCast extends Cast {
  dress() {
    if (!this.ok) return; const L = this.M?.ppl || [], k = JSON.stringify(L); if (k === this.k) return; this.k = k; for (const p of [...this.P]) this.del(p); this.ev = []; this.ow = this.me = this.tn = null; this.hp = []; this.gh = []; this.nm = {};
    for (const { nm, ...o } of L) { const p = this.add(o); if (nm) this.nm[nm] = p; } this.me = this.nm.me || null; this.man = this.nm.man || null; this.mv = 2;
  }
  at() { const p = this.v.meta?.sc === 'asa' && this.v.meta.ch !== 3 ? null : this.man || this.me; return p?.head && p.head[1] > .05 ? p.head : null; }
  home() { } out() { } knock() { } work() { } open() { } rest() { }
}

export class TokeiView extends UchiView {
  _init() { this.st = { ...this.st, ...JSON.parse(JSON.stringify(DEFAULTS)) }; this._norm(); this.TM = TMT; this.RL = RLT; this._tr = tr; this.ndu = 1; this.kk = null; this.hh = 0; this.amp = 1; this.zm = [.30, 1.2]; this.drift = [.05, .010, .12, .02]; this.lim = [-.62, .62, -.10, .66]; this.dofK = [1, .5, .15]; this.aoK = [.26, 1.35]; this.bloom = .12; }
  _uni() { return { uDo: un(Array.from({ length: 42 }, () => V4())), uTk: un(V4(0, 0, 1, -8.75)) }; }
  _mkCast() { return new TCast(this); }
  // ---- 外から使うもの
  set(o = {}) {
    const s = this.st, q0 = JSON.stringify(s), was = kind(s.scene); if (this.kr && o?.scene !== undefined && o.scene !== 'karakuri') return this; if (o?.scene !== undefined) this.aut = o.scene === 'auto' ? 1 : 0; for (const k in DEFAULTS) if (o?.[k] !== undefined) s[k] = o[k]; this._norm(); if (!this.ok) return this; if (was !== kind(s.scene)) { this.job = ++this.jobs; this.sid = (this.sid || 0) + 1; this.kk = null; } if (q0 !== JSON.stringify(s)) { if (!this.booted) this.late = 1; else { this._need(); this._wake(900); } } return this;
  }
  _norm() { const s = this.st; s.ch = clamp(Math.round(num(s.ch, 0)), 0, 10); if (this.aut) s.scene = AUTO(s.ch); if (!SCENES.includes(s.scene) || s.scene === 'auto') s.scene = 'mise'; s.dolls = (Array.isArray(s.dolls) ? s.dolls : []).filter(d => d && typeof d === 'object').slice(0, 40).map((d, i) => ({ k: KS[d.k] ? d.k : 'zakka', st: d.st === 'gone' || d.st === 'shut' ? d.st : 'open', c: Math.abs(Math.round(num(d.c, i))) % 12 })); if (!['na', 'ma', 'ka'].includes(s.me)) s.me = 'na'; s.deshi = s.deshi ? 1 : 0; s.name = String(s.name ?? '').trim().slice(0, 8) || DEFAULTS.name; return Object.assign(s, { nm: s.name, k: 'tokei', st: 'shut', live: true, old: .35, bld: 1, cut: 0, fix: 0, why: 'omoide' }); }
  _gk() { const s = this.st, c = kind(s.scene); return JSON.stringify(c === 'mise' ? [c, s.name, s.ch, s.deshi, s.me, s.ch < 6 ? 0 : s.dolls] : s.scene === 'tokei' ? [s.scene, s.name, s.me] : c === 'karakuri' ? [c, s.name, s.deshi, s.me, s.dolls] : [c, s.name, s.me, c === 'asa' && s.ch === 3]); }
  // ねじを巻く：かべの時計の針が、いっせいに進む
  async maku(ms = 3200) { if (!await this._rdy()) return wait(200); const a = this.hh; this.mk_ = 1; const ok = await this._anim(ms, k => { this.hh = a + 1.35 * io(clamp((k - .10) / .74)); this.amp = 1 + 1.1 * hill(.08, .34, .60, 1, k); }); this.mk_ = 0; this.amp = 1; if (ok) this.hh = a + 1.35; }
  // 10年目の正午。on(i)＝i番めの人形が前に来た／'me'＝理事長の人形／'end'＝みんなでおじぎ
  async karakuri(o = {}) {
    o ||= {}; const id = this.kr = this.krn = (this.krn || 0) + 1; this.tb = 0; try { await this._kara(o); } finally { if (this.kr === id) this.kr = this.tb = 0; }
  }
  // からくりを、さいごの絵まで飛ばす（のこりの on も、つづけてよばれる）
  tobasu() { if (this.kr) { this.tb = 1; this.job = ++this.jobs; } return this; }
  async _kara(o) {
    const p = { scene: 'karakuri' }; if (o.dolls) p.dolls = o.dolls; if (o.me) p.me = o.me; this.set(p); const ms = Math.max(1200, num(o.ms, 16000)), n = this.st.dolls.length, on = i => { try { o.on?.(i); } catch (e) { console.warn('からくり', e); } }; let i = 0, a = 0, b = 0, done = 0; const step = k => { if (done) return; this.kk = k; while (i < n && k > .16 + .56 * i / n) on(i++); if (!a && k > .78) { a = 1; this._ev('me'); on('me'); } if (!b && k > .92) { b = 1; this._ev('end'); on('end'); } };
    if (!this.ok) { for (const t0 = now(); ;) { const k = this.tb ? 1 : Math.min(1, (now() - t0) / ms); step(k); if (k >= 1) return; await wait(50); } } if (!await this._rdy()) return; this._ev('hajime'); const ok = this.tb ? 0 : await this._anim(ms, step); if (ok || this.tb && !this.dead) { step(1); this._wake(900); if (!this.run) this._once(); } done = 1;
  }
  focus(k = 'all') { return Object.getPrototypeOf(UchiView.prototype).focus.call(this, ['dai', 'kabe', 'ningyo', 'tokei', 'shut', 'who'].includes(k) ? k : 'all'); }
  // シャッターの向こう（uchi3d）だけの動きは、ここでは何もしない
  async kotsu(ms = 300) { return wait(Math.min(ms, 300)); } async hiraku() { } async kiru() { } async naosu() { } async kaiten() { }

  // ---- 組み立て
  *_atlas() { this.lab = '字'; const k = this.st.name; if (k === this.ak) { this.ak2 = k; this.atN = this.atC; return; } if (!this.booted && k === this.ak2) return; this._font(TOK, TEXT + k + 'なおします正午長ぐつ緑先代さわらないで年目十二三四五六七八九', 1); const cv = this.booted ? (this.atC2 ||= (() => { const c = document.createElement('canvas'); c.width = AW; c.height = AH; return c; })()) : this.atC; yield* paintT(cv, { nm: k }); this.ak2 = k; this.atN = cv; }
  *_build() {
    const s = JSON.parse(JSON.stringify(this.st)), c = kind(s.scene), g = new Geo(110000), G = new Geo(400), tk = s.scene === 'tokei', M = { sc: c, lt: tk ? 'tokei' : c, n: tk ? 0 : s.dolls.length, dolls: tk ? [] : s.dolls, ch: s.ch, deshi: s.deshi }; yield* this._atlas(); this.lab = c; yield* (c === 'karakuri' ? kane : c === 'mise' ? heya : mae)(g, G, s, M); this.lab = '形のしあげ'; yield 1; const q = g.build(); yield 1; const gl = G.build(); yield 1; this.lab = '光'; if (this.pl) { yield this.pl; this.pl = null; } yield* this._bake(q, c); this.nw = { q, gl, rt: this.nb, M, ak: this.ak2, at: this.atN }; this.tm.tri = q.ni / 3; this.tm.vert = q.getAttribute('position').count; return this.nw;
  }
  *_bake(q, c = this.meta?.sc) {
    const B = [], no = [1.5, 1.5, 1.5, 1.5], lt = this.lite ? .5 : 1, n = v => Math.max(2, Math.round(v * lt)), dr = (g, ax, y0, m, k, sk = no) => { for (const d of dome(n(m), ax, y0)) B.push({ g, d, w: 1 / (n(m) * k), sk }); }, pt = (g, p, w, n0, r = .10, up = .3, sk = no) => { const m = n(n0); for (let i = 0; i < m; i++) { const a = i * 2.39996; B.push({ g, p: [p[0] + Math.cos(a) * r, p[1] + (i % 2 ? .03 : -.03), p[2] + Math.sin(a) * r], a: [0, -1, 0], w: w / m, sk }); } if (up) for (let i = 0; i < 2; i++) B.push({ g, p: [p[0] + (i ? r : -r), p[1] + .02, p[2]], a: [0, 1, 0], w: w * up / 2, sk }); };
    if (c === 'mise') { const [lx, lz] = bAt(BN.man - .28, -.06); dr(0, [.60, .46, .66], .25, 26, .65); dr(1, [-.30, .60, .74], .30, 18, .65); pt(2, [lx, 1.10, lz + OZ], .85, 5, .03, .06); pt(3, [-.62, 2.03, -1.72 + OZ], .95, 7, .10, .30); pt(4, [1.52, 1.45, -4.45 + OZ], .5, 3, .14, 0); dr(5, [0, .22, 1], .5, 10, .75); pt(4, [1.55, .36, -1.42 + OZ], .20, 2, .06, .2); pt(6, [-1.62, 2.2, -1.25 + OZ], .75, 4, .30, .15); pt(7, [-.55, 2.42, -3.45 + OZ], .7, 4, .34, .15); this.nb = yield* this.LB.vert(q, B, { c: [-.2, 1.1, -2.3], r: 4.5, bias: .010, rad: .26 }); return; }
    const L = dome(n(36), [0, 1, 0], .02); for (const d of L) B.push({ g: 1, d, w: 2 / n(36), sk: no }); const kn = c === 'karakuri'; if (kn) { const { x: X, z: Z, yt } = DK; dr(0, [.12, .30, 1], .35, 18, .7); for (const a of [-1.2, -.45, .45, 1.2]) pt(2, [X + Math.sin(a) * 1.26, yt - .07, Z + Math.cos(a) * 1.26], .085, 2, .04, .4); } else pt(3, [0, 2.1, -.9], .8, 4, .3, .2); for (const [x, y, z, w] of [[-2.72, 4.6, 1.42, 1], [2.7, 5.5, 1.9, .5], [8.1, 4.6, 1.42, 1], [-8.1, 4.6, 1.42, 1]]) pt(7, [x, y, z], w, 2, .1, 0);
    this.nb = yield* this.LB.vert(q, B, { c: kn ? [0, 3.0, 2.6] : [0, 3.0, -1.2], r: kn ? 10.4 : 9.8, bias: .016, rad: .30 });
  }
  _swap() { if (!this.nw) return; const a = this.meta?.sc; super._swap(); const c = this.meta.sc; if (a !== c) { this.view = null; this.ev = null; this.t0 = this.t; } this.up = c === 'mise' ? 1 : 0; this.cu = c === 'mise' ? 1 : 0; this.kq = null; this.U.uCt.value = c === 'yonaka' ? .12 : .4; }
  // ---- 1コマごと
  _tick(dt, still) {
    const U = this.U, M = this.meta || {}, c = M.sc || 'mise', sn = still && !this.lz || this.calm, t = this.t, K = U.uTk.value; if (this.booted) this.bt ||= now(); this.st.time = M.lt || c;
    if (c === 'asa') { const q = this.calm || this.lz && still ? 3 : (t - (this.t0 || 0)) % 11, u = .092 * smooth(.6, 1.9, q) * (1 - smooth(7.4, 8.6, q)); this.up = u; if (q > 2.1 && q < 6.2 && !this.calm) { this.ct_ = (this.ct_ || 0) + dt * 22 * Math.max(0, Math.sin((q - 2.1) * 3.1)); while (this.ct_ > 1) { this.ct_--; const r = Math.random; this._p({ x: -.25 + 1.5 * r(), y: .05, z: .02, vx: (r() - .4) * .7, vy: .35 + .3 * r(), vz: .8 + .7 * r(), s: .040, sx: .65, l: 1.0 + .5 * r(), sh: 5, c: [.95, .80, .54], a: 1, g: 1.6, dr: 1.9, w: 9 * (r() - .5), ro: r() * 6 }); } } } else if (c === 'yonaka') { this.up = .010; if (!sn || !this.kq) { const a = Math.sin(t * 2.3) * smooth(-.3, .3, Math.sin(t * .55)); this.pose(P.WL, { x: -.035 * a - .02, y: .010 * a }); this.kq = 1; } }
    const a = U.uSh1.value; if (a.x !== this.up * 2.24) { a.x = this.up * 2.24; this.shD = 1; } K.x = this.hh; K.z = this.calm ? 0 : this.amp; if (c === 'karakuri') this._ningyo(this.kk ?? 0); else { K.y = 0; K.w = this.hh; }
    this._env(sn ? 1 : 1 - Math.exp(-dt * 3)); this.cast.tick(dt, sn, this); this._spr(dt); if (c === 'mise') { U.uBx.value.set(-.275, -2.29, 2.72, -.46); U.uCr.value.x = 2.55; } else { U.uBx.value.set(0, 3, 8.2, -.62); U.uCr.value.x = 3.4; }
  }
  // からくり：k＝進み（0 止まったまま … 1 おわったあと）
  _ningyo(k) {
    const sig = k + (k > 0 && k < 1 ? this.t : 0); if (this.kq === sig) return; this.kq = sig; const M = this.meta, L = M.dolls, n = L.length, U = this.U, D = U.uDo.value, K = U.uTk.value, R = DK.R, t = this.t; K.w = lerp(-8.75, 0, io(clamp(k / .068))); K.y = hill(.062, .080, .165, .21, k); const dr = io(clamp((k - .09) / .085)); this.pose(52, { ry: -1.70 * dr }); this.pose(53, { ry: 1.70 * dr });
    const dl = Math.min(TAU / Math.max(n, 1), .42), full = dl < .4199, q0 = (k - .16) / .56, q = q0 < .97 ? q0 : q0 > 1.03 ? 1 : q0 - (q0 - .97) ** 2 / .12, f = q0 < 0 ? -2.6 * (1 - smooth(.07, .16, k)) : q * n, e = io(clamp((k - .72) / .055)), A = Math.min(1.36, .36 + .125 * n), bw = hill(.925, .945, .965, .99, k), m = Math.ceil(n / 2);
    for (let i = 0; i < n; i++) {
      const d = L[i]; let a = dl * (i - f), hid = 0; if (full) { a = ((a + PI) % TAU + TAU) % TAU - PI; a = a + Math.sign(a || 1) * .34 * e * (1 - Math.abs(a) / PI); } else { hid = Math.abs(a) > 2.7 && e < .02; const b = i < m ? lerp(-A, -.36, m > 1 ? i / (m - 1) : 1) : lerp(.36, A, n - m > 1 ? (i - m) / (n - m - 1) : 0); a = lerp(Math.max(a, -2.6), b, e); }
      this.pose(10 + i, { x: Math.sin(a) * R, z: Math.cos(a) * R, ry: a, s: hid ? 0 : 1 }); const op = Math.max(1 - smooth(.30, .86, a), e), w = Math.sin(t * 7 + i * 1.7), up = hill(-.42, -.18, .34, .60, a) * (1 - e), b = hill(-.95, -.72, -.52, -.36, a) * (1 - e), o = D[i];
      if (d.st === 'open') o.set(op, up * (1.95 + .22 * w) + .12 * e, up * .25, .55 * b + .80 * bw); else if (d.st === 'shut') { const r = Math.max(hill(-.70, -.30, .30, .62, a), e); o.set(.10 * op + .36 * r, 0, 0, -(.090 + .004 * w * (1 - bw) + .012 * bw) * Math.max(r, .001)); } else o.set(0, .10 * up, 0, .62 * Math.max(hill(-.55, -.25, .15, .45, a) * (1 - e), bw));
    }
    const y = lerp(-.47, .125, io(clamp((k - .738) / .05))), pl = smooth(.80, .845, k), hi = smooth(.845, .87, k) * (1 - bw); this.pose(50, { x: 0, y, z: 1.10, s: k > .72 ? 1 : 0 }); this.pose(51, { x: .052, y, z: 1.105, ry: lerp(1.30, -.16, io(pl)), s: k > .72 ? 1 : 0 }); D[40].set(0, hi * (2.35 + .26 * Math.sin(t * 7.5)), 0, .70 * bw);
  }
  // 見ている人たちの、しぐさ
  _ev(k) {
    const N = this.cast?.nm; if (!N) return; const all = f => { for (const q in N) if (N[q]) f(N[q], q); }, C = this.cast; if (k === 'hajime') { C.ev = []; all((p, q) => p.set({ act: q === 'g' ? 'photo' : 'look', v: 1, mood: q === 'man' ? null : 'wow', again: 1 })); C.at_(3.0, () => all((p, q) => q !== 'g' && p.set({ act: 'stand', v: 0, mood: q === 'man' ? null : 'smile' }))); C.at_(4.6, () => { N.b?.set({ act: 'point', v: 0, mood: 'joy' }); N.d?.set({ act: 'clap', mood: 'joy' }); N.a?.set({ act: 'talk', mood: 'joy' }); }); }
    else if (k === 'me') { N.me?.set({ act: 'look', v: 2, mood: 'wow', again: 1 }); N.man?.set({ act: 'stand', v: 0, mood: 'smile' }); }
    else { all((p, q) => p.set(q === 'me' || q === 'man' || q === 'deshi' ? { act: 'bow', v: 0, again: 1, mood: 'smile' } : { act: 'clap', mood: 'joy' })); C.at_(3.6, () => { for (const q of ['me', 'man', 'deshi']) N[q]?.set({ act: 'stand', v: 0, mood: 'smile' }); }); this._kami(); }
  }
  _kami() { const C = [[.95, .30, .16], [.98, .72, .12], [.30, .66, .58], [.18, .55, .80], [.98, .95, .86]], r = Math.random; for (let i = 0; i < 90; i++) this._p({ x: DK.x + (r() - .5) * 4.6, y: 3.9 + 1.6 * r(), z: DK.z + .2 + 2.6 * r(), vx: (r() - .5) * .5, vy: -.35, s: .055, sx: .7, l: 3.4 + 1.6 * r(), sh: 5, ro: r() * 6, w: 3 * (r() - .5), c: C[i % 5], a: 1, g: .22, dr: .9, d: r() * 1.4 }); }
  // ---- カメラ
  _goal() {
    const asp = this.w / this.h, nar = clamp((1.35 - asp) / .7), c = this.meta?.sc || 'mise', f = this.st.scene === 'dai' && this.fo === 'all' ? 'dai' : this.mk_ && this.fo === 'all' ? 'kabe' : this.fo, V = (Q, yaw, pit, fov, O, sp = 2.4) => { const r = this._fit(Q.map(q => [q[0] - O[0], q[1] - O[1], q[2] - O[2]]), yaw, pit, fov, asp, [0, 0, 0]); r.T = r.T.map((v, i) => v + O[i]); r.sp = sp; return r; } /* O のまわりで計る（部屋の奥の物にも、ちゃんと寄れる） */, bx = (x0, y0, z0, x1, y1, z1) => { const o = []; for (const x of [x0, x1]) for (const y of [y0, y1]) for (const z of [z0, z1]) o.push([x, y, z]); return o; };
    if (c === 'mise') {
      if (f === 'dai' && this.meta.ch >= 9) { const Q = []; for (const [x, y, z] of [[-.68, .75, -.02], [-.06, .75, -.02], [-.06, 1.10, -.17], [-.68, 1.10, -.17]]) { const q = bAt(x, z); Q.push([q[0], y, q[1] + OZ]); } return V(Q, BN.ry - .10, .22, 22, [.2, .9, -2.4]); }   /* 9章＝まだ木のままの1人と、小さなパイプいす */
      if (f === 'dai' || f === 'who') { const Q = []; for (const x of f === 'who' ? [-.86, -.02] : [-.92, .86]) for (const [y, z] of [[.74, .30], [f === 'who' ? 1.42 : 1.36, -.42]]) { const q = bAt(x, z); Q.push([q[0], y, q[1] + OZ]); } return V(Q, BN.ry - (f === 'who' ? .30 : .16), .30, 24, [.4, 1, -2.4]); }
      if (f === 'kabe') return V([[-2.6, 1.0, -1.5 + OZ], [-2.6, 2.5, -1.5 + OZ], [-2.6, 2.5, -4.2 + OZ], [-2.6, .75, -4.2 + OZ], [1.0, 2.5, -4.2 + OZ], [1.0, .75, -4.2 + OZ]], .70, .05, 25, [-1, 1.6, -3.6]);
      if (f === 'ningyo' && this.meta.ch === 6) { const Q = []; for (const [x, y, z] of [[-.64, .02, .44], [.64, .02, .44], [.64, .42, -.41], [-.46, 1.10, -.62], [.04, 1.10, -.62]]) { const q = kAt(x, z); Q.push([q[0], y, q[1] + OZ]); } return V(Q, .56, .38, 24, [KO.x, .1, KO.z + OZ]); }
      if (f === 'ningyo') return V([[-2.0, .52, -.02 + OZ], [-2.0, .52, -2.52 + OZ], [-2.5, 1.28, -2.52 + OZ], [-2.5, 1.28, -.02 + OZ]], this.meta.ch >= 9 ? 1.32 : 1.22, this.meta.ch >= 9 ? .40 : .24, 24, [-2.3, .9, -1.4]);   /* からくりの箱があるころは、少し上から */
      if (f === 'tokei') return V([[.20, 1.46, -4.2 + OZ], [1.06, 1.46, -4.2 + OZ], [1.06, 2.02, -4.2 + OZ], [.20, 2.02, -4.2 + OZ]], .26, .02, 22, [.6, 1.7, -4.5]);
      if (this.meta.ch === 6) return V([[-1.55, .0, -.62], [-.42, .0, -.40], [.10, .0, -1.75], [.52, 1.42, -2.75], [-2.45, 1.95, -2.2], [-.9, 2.05, -4.4]], .74, .32, 24, [-.8, .8, -1.9]);   /* 6章：ゆかの小さな通りが主役 */
      return V([[-2.6, .30, -.10], [-2.6, 2.56, -.35], [-2.6, 2.62, -4.5], [1.95, 2.62, -4.5], [lerp(2.0, 1.75, nar), .10, -3.4], [.95, -.10, -.55], [-1.2, -.02, -.12]], .78, .27, 24, [-.3, 1.1, -2.3]);
    }
    if (c === 'asa') { if (f === 'who' && this.meta.ch === 3) return V([[-2.0, .70, 1.15], [-.25, .70, 1.15], [-.25, 1.78, 1.15], [-2.0, 1.78, 1.15]], .10, .02, 24, [-1.1, 1.2, 1.15]); if (f === 'shut' || f === 'dai') return V([[-1.0, -.02, .7], [1.5, -.02, .7], [1.5, .98, 0], [-1.0, .98, 0]], .24, .05, 25, [0, .5, 0], 1.6); return V([[-2.35, -.02, 1.1], [2.35, -.02, .9], [2.5, 3.50, .16], [-2.5, 3.50, .16]], .20, .0, 27, [0, 1.7, 0]); }
    if (c === 'yonaka') { if (f === 'kabe' || f === 'who' || f === 'dai') return V([[-1.95, 3.6, 0], [1.55, 3.6, 0], [1.55, 5.0, 0], [-1.95, 5.0, 0]], .10, -.10, 24, [0, 4.3, 0]); if (f === 'shut') return V([[-1.2, -.02, .6], [1.5, -.02, .6], [1.5, 1.3, 0], [-1.2, 1.3, 0]], .22, .03, 25, [0, .6, 0]); return V([[-2.5, -.02, 1.5], [2.5, -.02, 1.0], [2.6, 5.05, .1], [-2.6, 5.05, .1]], .16, -.05, 28, [0, 2.5, 0]); }
    const k = this.kk ?? (f === 'ningyo' ? .4 : 0), X = DK.x, Z = DK.z, T = [X, 1.8, Z + .4]; if (f === 'who' && this.meta.lt !== 'tokei') return V([[X - 2.34, .80, 2.0], [X - 1.46, .80, 2.0], [X - 1.46, 1.74, 2.0], [X - 2.34, 1.74, 2.0]], .16, .02, 24, [X - 1.9, 1.3, 2.0]); if (this.kk === null && f === 'tokei') return V(bx(X - .62, 2.0, Z + .4, X + .62, 3.3, Z + .45), .06, -.03, 24, [X, 2.6, Z]);
    if (k > .775 && k < .915) return V([[X - .33, .885, Z + 1.2], [X + .31, .885, Z + 1.2], [X + .31, 1.34, Z + 1.1], [X - .33, 1.34, Z + 1.1]], .05, .085, 22, [X, 1.1, Z + 1.1], 3.2);
    if (k > .125 && k <= .775) { const u = (k - .125) / .65; return V([[X - .90, .74, Z + 1.0], [X + .90, .74, Z + 1.0], [X + .90, 1.46, Z + 1.1], [X - .90, 1.46, Z + 1.1]], lerp(.30, -.26, smooth(0, 1, u)), .10, 23, [X, 1.1, Z + 1], 2.0); }
    return V(k >= .915 ? [[X - 2.3, -.02, Z + 2.2], [X + 2.3, -.02, Z + 2.2], [X + .7, 4.2, Z], [X - .7, 4.2, Z]] : [[X - 1.5, -.02, Z + 1.4], [X + 1.5, -.02, Z + 1.4], [X + .5, 4.98, Z], [X - .5, 4.98, Z]], k >= .915 ? -.06 : -.14, k >= .915 ? .07 : -.01, 26, T, 1.9);
  }
  pick(x, y) {
    if (!this.booted) return null; const c = this.meta?.sc, R = Q => { let a = 1e9, b = 1e9, d = -1e9, e = -1e9; for (const q of Q) { const p = this._px2(...q); a = Math.min(a, p[0]); d = Math.max(d, p[0]); b = Math.min(b, p[1]); e = Math.max(e, p[1]); } return x >= a && x <= d && y >= b && y <= e; }, w = this.cast?.at?.(); if (w) { const q = this._px2(...w); if (Math.hypot(q[0] - x, q[1] - y) < Math.max(16, this.h * .055)) return 'who'; }
    if (c === 'mise') { if (this.meta.ch === 6) { const Q = []; for (const x of [-KO.w / 2, KO.w / 2]) for (const [y, z] of [[.02, KO.d / 2], [.45, -KO.d / 2]]) { const q = kAt(x, z); Q.push([q[0], y, q[1] + OZ]); } if (R(Q)) return 'ningyo'; } const D = []; for (const a of [-BN.w / 2, BN.w / 2]) for (const [h, z] of [[.55, .3], [1.25, -.25]]) { const q = bAt(a, z); D.push([q[0], h, q[1] + OZ]); } if (R(D)) return 'dai'; if (R([[-2.05, .5, OZ], [-2.05, .5, -2.6 + OZ], [-2.55, 1.2, OZ], [-2.55, 1.2, -2.6 + OZ]])) return 'ningyo'; if (R([[.28, 1.5, -4.5], [.92, 2.0, -4.5]])) return 'tokei'; return R([[-2.6, .9, OZ], [-2.6, 2.6, OZ], [-2.6, 2.6, -4.5], [1.9, 2.6, -4.5], [1.9, .8, -4.5]]) ? 'kabe' : null; }
    if (c === 'karakuri') { const { x: X, z: Z } = DK; if (R([[X - 1.3, .75, Z + 1], [X + 1.3, 1.5, Z + 1]])) return 'ningyo'; return R([[X - .8, 1.5, Z + .3], [X + .8, 4.5, Z + .3]]) ? 'tokei' : null; } if (c === 'yonaka' && R([[-1.9, 3.7, 0], [1.5, 4.95, 0]])) return 'kabe'; return R([[-2.4, 0, .1], [2.4, 2.5, .1]]) ? 'shut' : null;
  }
  _shadow() { const c = this.meta?.sc; this.rd.render(this.scS, this._sun(c === 'mise' ? [-2.8, -.1, -4.7, 2.3, 2.8, .2] : c === 'karakuri' ? [-1.6, -.05, -.6, 6.8, 4.9, 5.4] : [-6.2, -.1, -1.7, 6.2, 7.6, 3.2])); }
}
