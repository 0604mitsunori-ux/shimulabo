// 帳場の3D：本体（2026-12-27 担当K）
// 合言葉「今夜の空室は、明日には売れない。」──壁に残っている鍵が、売れ残った部屋。
//   const c = new ChobaView(el); c.set({ rooms, tonight, shut, month, day, wx, snow, dark }); await c.run({ nights, ms, onDay }); await c.book({ pages }); c.focus('kabe'|'cho'|'tel'|'all'); c.pulse('phone'|'bell'|'cancel'|'coin')
import { View, THREE, u, V3, V4, DEAD, nap } from './choba3d-core.js';
import { TexSet, TexOne, Env, LightBake, dome } from './choba3d-bake.js';
import { C, CN, G_WOOD, G_HARD, G_KEYAKI, SKY_CHOBA, KEYS, COL, FNT, TW, TH, PG, canvas, tex, drawNames, namesG, wakeText, drawCal, drawPage, lineX } from './choba3d-tex.js';
import { mats, ZB } from './choba3d-gl.js';
import { keyGeo, acrGeo, roomGeo, pageGeo, daiGeo, wallGeo, outGeo, receivers, BD, BOOK, TEL, BELL, TRAY, AND, CLK } from './choba3d-room.js';
import { Geo, rng, clamp, lerp, smooth, min, max, abs, sin, cos, sqrt, floor, round, PI, TAU } from './choba3d-geo.js';
const ceil = Math.ceil;
const lin = c => [c >> 16 & 255, c >> 8 & 255, c & 255].map(v => { v /= 255; return v * v * (.8 * v + .2); });
const D = 26, ease = k => k * k * (3 - 2 * k), KN = Object.fromEntries(KEYS.map((k, i) => [k, i + 1])); // 部屋の状態：0 鍵が残っている  1〜6 売れた（通り道の番号）  7 休み
const SEA = m => m >= 3 && m <= 5 ? 0 : m >= 6 && m <= 8 ? 1 : m >= 9 && m <= 11 ? 2 : 3;
// 時間ごとの、窓の光と空の色： 朝・夕方・日ぐれ・夜ふけ
const TOD = [{ t: [.34, .46, .70], b: [.98, .84, .66], w: [1.35, 1.32, 1.35], a: 1.35 }, { t: [.12, .12, .30], b: [1.05, .44, .17], w: [.95, .56, .46], a: 1.1 }, { t: [.030, .036, .115], b: [.205, .125, .215], w: [.21, .22, .46], a: 1 }, { t: [.004, .006, .020], b: [.016, .019, .046], w: [.055, .070, .165], a: .84 }];
const LEAF = [[.95, .56, .66], [.10, .24, .09], [.66, .13, .045], [.20, .22, .20]], GND = [[.10, .12, .06], [.06, .10, .05], [.15, .08, .04], [.10, .10, .11]];

export class ChobaView extends View {
  constructor(el) {
    super(el, { name: 'CHOBA3D', bg: '#1c1310', label: '旅館の帳場。壁に、今夜まだ売れていない部屋の鍵が残っています' });
    this.o = { rooms: 15, tonight: {}, shut: 0, month: 11, day: 12, wx: 'hare', snow: false, dark: 0 }; this.R = []; this.foc0 = 'all'; this.cur = null; this.tod = 2.25; this.todT = 2.25; this.late = 0; this.dk = 0; this.sp = 4.2; this.W8 = []; this.pl = { phone: 9, bell: 9, coin: 9, bad: 9 }; this.tk = 0; this.bkOn = 0; this._deal({}, 0, 1); if (this.ok) this.ready = this._boot().catch(e => { if (e !== DEAD) { console.error(e); this.ok = false; this.host.style.display = 'none'; } return this; });
  }
  /* ── 作る ── */
  async _boot() {
    const t0 = performance.now(), T = this.tm = {}, mk = k => { T[k] = Math.round(performance.now() - t0); }, U = this.U, L = this.lite; await nap(0); this.cN = canvas(TW, TH); await this._run(wakeText(this.cN), 'wake'); this.mats = mats(this); const S = this.C, M = this.mats; if (this.dead) throw DEAD;
    // 色
    ['ota', 'kai', 'dai', 'tel', 'hp', 'joren', 'shut'].forEach((k, i) => { const c = lin(COL[k]); S.uCh.value[i + 1].set(c[0], c[1], c[2], 1); });
    U.uTn.value.set(1.0, .20, .98, .50); U.uGr.value.set(.012, .007, .010, 0); U.uSQ.value.set(.052, .03, .92, .0012); U.uRQ.value.set(1, 1, 0, 0);
    // 絵の板（GPUで描く模様）と、まわりの景色
    this.ts = new TexSet(this, L ? 256 : 512, CN); const a = this.ts.split(G_WOOD, [[0, 1, 2], [3, 5], [4]]), b = this.ts.split(G_HARD, [[0, 2], [1, 5], [3, 4]]); this.ky = new TexOne(this, L ? 1024 : 2048, L ? 384 : 768, G_KEYAKI); this.env = new Env(this, SKY_CHOBA, L ? 48 : 96); this.lb = new LightBake(this, { size: L ? 768 : 2048 }); await this._br();
    const c1 = this._pre([M.acr, M.obj, M.wall, M.dai, ...this.ts.mats, ...this.ky.mats, ...this.env.mats, ...this.lb.mats, ...Object.values(this.pm), ...Object.values(M)].filter((m, i, A) => A.indexOf(m) === i));
    // 形
    const O = new Geo(60000); O.lo = L ? .6 : 1; const og = await this._run(function* () { yield* roomGeo(O); yield; return O.build(); }(), 'geo'); await this._br(); const pg = pageGeo().build(); await this._br(); const kg = keyGeo(0).build(), kg2 = keyGeo(1).build(), ag = acrGeo().build(); await this._br(); const rc = receivers(og, pg); mk('形'); await this._br();
    const add = (g, m, ly = 1, s = this.sc) => { const o = new THREE.Mesh(g, m); o.frustumCulled = false; o.matrixAutoUpdate = false; if (ly) o.layers.enable(1); s.add(o); return o; }; this.oG = og; this.obj = add(og, M.obj); this.dai = add(daiGeo().build(), M.dai, 0); this.wall = add(wallGeo().build(), M.wall); this.page = add(pg, M.page, 0); this.out = add(outGeo().build(), M.out, 0); this.out.renderOrder = 5;
    // 鍵（同じ形を、部屋の数だけ）
    const mxn = 60, ia = k => { const q = new THREE.InstancedBufferAttribute(new Float32Array(mxn * 4), 4); q.setUsage(THREE.DynamicDrawUsage); this[k] = q; return q; }; ia('iP'); ia('iA'); ia('iB'); const inst = g => { const q = new THREE.InstancedBufferGeometry(); for (const k in g.attributes) q.setAttribute(k, g.attributes[k]); q.setIndex(g.index); q.setAttribute('iP', this.iP); q.setAttribute('iA', this.iA); q.setAttribute('iB', this.iB); q.instanceCount = 0; q.boundingSphere = og.boundingSphere; return q; }; this.kgs = [inst(kg), inst(kg2)]; this.kgr = [inst(kg.lo || kg), inst(kg2.lo || kg2)]; this.key = add(this.kgs[0], M.key, 0); this.keyR = add(this.kgr[0], M.key); this.keyR.layers.set(1); this.acr = add(inst(ag), M.acr); this.shk = add(this.kgr[0], M.shk, 0, this.ss);
    // 落ちるもの（花びら・もみじ・雪・雨）
    { const n = 70, g = new THREE.InstancedBufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(new Float32Array([-1, -1, 0, 1, -1, 0, 1, 1, 0, -1, 1, 0]), 3)); g.setIndex([0, 1, 2, 0, 2, 3]); const r = rng(9); g.setAttribute('aR', new THREE.InstancedBufferAttribute(new Float32Array(Array.from({ length: n * 4 }, r)), 4)); g.instanceCount = n; g.boundingSphere = og.boundingSphere; this.fall = add(g, M.fall, 0, this.so); }
    await c1; mk('組み立て');
    // 模様を描く
    await this._run(this.ts.paint([[C.flat, a[0], 0, 0], [C.sugi, a[1], 1, .010], [C.hinoki, a[2], 2, .008], [C.juraku, a[3], 3, .016], [C.washi, a[4], 4, .008], [C.kuro, a[5], 5, .010], [C.brass, b[0], 0, .006], [C.lacq, b[1], 1, .004], [C.cloth, b[2], 2, .012], [C.glaze, b[3], 3, .006], [C.bake, b[4], 4, .004], [C.scr, b[5], 5, .006]]), 'ts'); this.ts.mips(); U.uT.value = this.ts.a.texture; U.uNr.value = this.ts.n.texture; await this._br(); await this._run(this.ky.paint(0, .0016), 'ky'); S.uKa.value = this.ky.a.texture; S.uKn.value = this.ky.n.texture; await this._run(this.env.bake(), 'env'); U.uEnv.value = this.env.t.texture; mk('模様');
    // 光を焼く
    const sm = this._lamps(L); const oc = og; const bk = await this._run(this.lb.vert(rc, sm, { c: [0, 3.4, -2], r: 13.5, bias: .0032, rad: 1.5, occ: oc }), 'lb'); this.bk = bk; for (const t of bk.rt.texture) { t.minFilter = t.magFilter = THREE.LinearFilter; } U.uVL.value = S.uVL ? bk.a : bk.a; S.uLr.value.set(rc.rows[1], rc.rows[2], rc.rows[3], rc.rows[0]); mk('光');
    // 文字と絵
    await this._run(namesG(this.cN, this.nn = this.o.rooms > 30 ? 60 : 30), 'nm'); this.tN = tex(this.cN); S.uNm.value = this.tN; await this._br(); this.cD = canvas(1024, 512); await this._run(decal(this.cD), 'dc'); this.tD = tex(this.cD); S.uDk.value = this.tD; await this._br(); this.cC = canvas(512, 640); this.tC = tex(this.cC); S.uCa.value = this.tC; this.cP = [canvas(PG.w, PG.h), canvas(PG.w, PG.h)]; this.tP = this.cP.map(c => tex(c, { anisotropy: 8 })); S.uPa.value = this.tP[0]; S.uPb.value = this.tP[1]; const LN = await this._run(drawPage(this.cP[0], { t: '今月', fill: .5, by: { ota: .4, kai: .1, dai: .05, tel: .2, hp: .15, joren: .1 } }, 3)); this.ln = [LN, []]; this._lines(); this.tP[0].needsUpdate = true; await this._br(); mk('字');
    S.uBk.value.set(BOOK.x, BOOK.z, BOOK.w, BOOK.y); S.uPv.value[1].set(TEL[0], 1.4, TEL[2] - .4); S.uPv.value[2].set(...BELL); S.uPv.value[5].set(CLK[0], CLK[1], 0); S.uPv.value[6].set(CLK[0], CLK[1], 0); S.uMv.value[4].set(0, 99, 0, 0); this.sun([0, .755, .656], [0, 4.6, ZB + .2], 7.4, 4.8, 8);
    await this._idle(); let a0 = performance.now(); for (const k of ['lb', 'ts', 'ky', 'env']) { a0 = performance.now(); this[k].done(); this._blk(a0, 'done-' + k); await this._br(); } a0 = performance.now(); this.n0 = 0; this._apply(); this._blk(a0, 'apply'); await this._br(); a0 = performance.now(); this._deal(this.o.tonight, this.o.shut, 1); this._size(1); this.cur = null; this._cam(0, 1); this.tick(0); this._write(1); this._blk(a0, 'set'); await this._up([this.tN, this.tD, this.tC, ...this.tP]); await this._warm(this.ss, this.lc, this.shT); await this._warm(this.sc, this.cam, this.rtC); await this._warmPost();
    document.fonts?.load && document.fonts.load('700 40px "Kaisei Decol"', '松').then(f => { if (f.length && this.ok) { this._names(1); this._cal(); this._wake(1); } }).catch(() => { }); this.booted = true; this.T1 = performance.now(); if (this.go) this._wake(1); else this.frame(0); mk('できた'); return this;
  }
  // 光の置き場所：0 部屋のうす明かり 1 行灯 2 鍵の板の灯り 3 窓
  _lamps(L) {
    const s = [], n = L ? 14 : 46, d = dome(n, -.12); let nm = 0; for (const v of d) nm += (.55 + .45 * v[1]) * max(0, v[1]); for (const v of d) s.push({ g: 0, w: (.55 + .45 * v[1]) / nm, d: v }); const A = L ? [[0, 2]] : [[-.4, 1.0], [.4, 1.5], [-.3, 2.1], [.3, 2.7], [0, 3.3], [-.35, 1.7], [.35, 2.3], [0, 3.8]]; for (const [z, y] of A) s.push({ g: 1, w: 15 / A.length, p: [AND[0], y, AND[2] + z], a: [-1, -.02, .12] });
    const B = L ? [-3.5, 0, 3.5] : [-6, -4.6, -3.2, -1.7, 0, 1.7, 3.2, 4.6, 6]; for (const x of B) s.push({ g: 2, w: 150 / B.length, p: [x, 11.2, -3.4], a: [0, -.76, -.62] }); const W = L ? [[-11, 4], [-9.4, 6]] : [[-13.4, 1.2], [-9.2, 1.5], [-11.3, 2.6], [-13, 4.4], [-9, 4.2], [-11, 5.2], [-12.8, 7.3], [-9.6, 7.0], [-10.3, 3.4], [-8.7, 5.9]]; for (const [x, y] of W) s.push({ g: 3, w: 105 / W.length, p: [x, y, -8.95], a: [.6, -.1, .8] }); return s;
  }
  /* ── 決まった形をとる関数 ── */
  set(o = {}) { const p = this.o; this.o = { ...p, ...o, tonight: { ...(o.tonight || p.tonight) } }; this.o.rooms = clamp(round(+this.o.rooms || 15), 1, 60); this.o.dark = clamp(+this.o.dark || 0); this.ti = 0; this.tod = this.todT = 2.25; this.bkOn = 0; for (const r of this.R) r.lt = 0; this.sp = 3.6; if (!this.ok) return this; const fresh = this.o.rooms !== this.R.length || !this.booted; if (this.booted) { this._apply(); this._deal(this.o.tonight, this.o.shut, fresh || this.still); this._wake(1); } return this; }
  // 1か月。はじめの夜と終わりの夜はゆっくり、あいだは早回し
  async run({ nights = [], ms = 6500, onDay = null } = {}) {
    const n = nights.length; if (!n) return; const id = this.ti = (this.ti || 0) + 1; await this.ready; const w = nights.map((_, i) => i === 0 ? 5 : i === 1 ? 2.6 : i === n - 1 ? 7 : i === 2 ? 1.6 : 1), W = w.reduce((a, b) => a + b, 0); if (n < 4) w.fill(1);
    const T = w.map(q => q / (n < 4 ? n : W) * ms); let t = performance.now(), tl = t; for (let i = 0; i < n; i++) {
      if (this.ti !== id) return; const q = nights[i] || {}, d = T[i], slow = d > 620; try { onDay?.(i); } catch (e) { console.error(e); } if (this.ok && this.booted && !this.dead) {
        this.o.day = i + 1; this.o.tonight = { ...q }; this.o.shut = q.shut || 0; this._cal(); this.sp = clamp(1000 / d * 2.6, 3.4, 11); this.dly = slow ? d * .30 / 1000 : d * .25 / 1000; if (slow && !this.still) { for (const r of this.R) r.lt = 0; if (n > 3 && i === 0) { this.tod = 1; this.todT = 1; } this._deal(q, q.shut || 0, 0); this.todT = 2.25; } else { this._deal(q, q.shut || 0, this.still); for (const r of this.R) if (!r.goal) r.lt = 0; this.todT = 2.25; }
        this._wake(this.still ? 1 : 0);
      }
      tl += d; if (slow) { await this._till(tl - d * .42); if (this.ti !== id) return; if (this.ok) { for (const r of this.R) r.lt = r.goal ? 0 : 1; this.todT = 3; this._wake(this.still ? 1 : 0); } } await this._till(tl);
    }
    this.todT = 3;
  }
  _till(t) { const d = t - performance.now(); return d > 1 ? nap(d) : Promise.resolve(); }
  // 宿帳をめくる：1見開きずつ、右から左へ、筆の字がならんでいく
  async book({ pages = [] } = {}) {
    if (!pages.length) return; const id = this.bi = (this.bi || 0) + 1; await this.ready; if (!this.ok || !this.booted) { for (const _ of pages) await nap(900); return; } const S = this.C, W = S.uWr.value; this.focus('cho'); this.bkOn = 1; let sd = 7; const put = async (k, p) => { this.ln[k] = await this._run(drawPage(this.cP[k], p, sd++)); this.tP[k].needsUpdate = true; this._lines(); }; const cnt = p => p.fill > 0 ? max(1, round(PG.n * min(1, p.fill))) : 0;
    try {
      const flip = async (p, first) => { const b = this.pb ? 0 : 1; void b; await put(1, p); W.y = 0; W.z = -1; S.uCx.value.set(BOOK.x, 0, 1, 0); if (this.still) { this._swap(); W.x = 24; this._wake(1); return nap(first ? 500 : 900); } await this._to(v => { S.uTu.value = ease(v); S.uCx.value.y = cos(v * PI) * 1.2; }, .72); this._swap(); W.x = 0; const c = cnt(p); await this._to(v => W.x = v * (c + 1), .30 + .85 * sqrt(c / 24)); W.x = 24; return nap(c < 5 ? 900 : 260); };
      await nap(this.still ? 60 : 520); for (let i = 0; i < pages.length; i++) { if (this.bi !== id) return; await flip(pages[i], !i); }
    } catch (e) { if (e !== DEAD) throw e; }
  }
  // 見開きを入れかえる（めくり終わった紙を、右のページにする）
  _swap() { const S = this.C;[this.cP[0], this.cP[1]] = [this.cP[1], this.cP[0]];[this.tP[0], this.tP[1]] = [this.tP[1], this.tP[0]];[this.ln[0], this.ln[1]] = [this.ln[1], this.ln[0]]; S.uPa.value = this.tP[0]; S.uPb.value = this.tP[1]; S.uWr.value.x = S.uWr.value.y; S.uTu.value = 0; S.uCx.value.z = 0; this._lines(); }
  _lines() { const v = this.C.uLn.value; for (let k = 0; k < 2; k++) for (let i = 0; i < 24; i++) v[(k * 24 + i) >> 2].setComponent(i & 3, KN[this.ln[k]?.[i]] || 0); }
  // 0→1 へ動かす。描いていない時（裏のタブ・stop中）も、必ず終わる
  _to(f, s) { return new Promise(r => { const q = { f, s, t: 0, r }; if (!this._can() || this.still) { f(1); this._wake(1); return r(); } this.W8.push(q); this._wake(); setTimeout(() => { if (!q.x) { q.x = 1; this.W8 = this.W8.filter(k => k !== q); f(1); r(); } }, s * 1000 + 1500); }); }
  flush() { for (const q of this.W8.splice(0)) if (!q.x) { q.x = 1; q.f(1); q.r(); } }
  focus(k = 'all') { this.foc0 = k; this._wake(1); return this; }
  pulse(k, by) {
    if (!this.ok || !this.booted) return this; if (k === 'star' || k === 'smile' || k === 'arrive' || k === 'good') k = 'bell'; if (k === 'phone' || k === 'bell' || k === 'coin' || k === 'bad') { this.pl[k] = 0; if (k === 'coin') this.pl.cn = 1; } else if (k === 'cancel') { const L = this.R.map((r, i) => i).filter(i => this.R[i].goal > 0 && this.R[i].goal < 7 && (!by || this.R[i].goal === KN[by])); if (L.length) { const r = this.R[L[floor(L.length * .37)]]; r.goal = 0; r.dl = this.still ? 0 : .25; r.lt = 0; if (this.still) this._deal(null, 0, 1); const S = this.C, n = this.ln[0].length; if (n) { S.uWr.value.z = min(n - 1, floor(n * .45)); this._to(v => S.uWr.value.w = v, .45); } } } this._wake(1); return this;
  }
  free() { this.ts?.free(); this.ky?.free(); this.env?.free(); this.bk?.rt.dispose(); for (const t of [this.tN, this.tD, this.tC, ...(this.tP || [])]) t?.dispose(); }
  /* ── 部屋 ── */
  // 夜の予約を、部屋へわりふる。変わる所だけを動かす
  _deal(t, shut, snap) {
    const n = this.o.rooms, fresh = this.R.length !== n; if (fresh) { this.R = Array.from({ length: n }, () => ({ k: 1, g: 0, kind: 0, goal: 0, dl: 0, lt: 0, gr: 0, a: 0, av: 0, b: 0, bv: 0, c: 0, cv: 0 })); const r = rng(n * 31 + 7), q = [...Array(n).keys()]; for (let i = n - 1; i > 0; i--) { const j = floor(r() * (i + 1));[q[i], q[j]] = [q[j], q[i]]; } this.ord = q; this._lay(); } const R = this.R, O = this.ord;
    if (t) {
      const sh = clamp(round(shut || 0), 0, n), c = KEYS.map(k => max(0, round(+t[k] || 0))); let left = n - sh; for (let i = 0; i < 6; i++) { c[i] = min(c[i], left); left -= c[i]; } for (let i = 0; i < n; i++) { const s = i >= n - sh; if (s) R[i].goal = 7; else if (R[i].goal === 7) R[i].goal = 0; }
      const by = [0, 0, 0, 0, 0, 0]; for (const r of R) if (r.goal > 0 && r.goal < 7) by[r.goal - 1]++; for (let i = n - 1; i >= 0; i--) { const r = R[O[i]]; if (r.goal > 0 && r.goal < 7 && by[r.goal - 1] > c[r.goal - 1]) { by[r.goal - 1]--; r.goal = 0; } } const E = O.filter(i => !R[i].goal); let e = 0; const add = c.map((v, i) => v - by[i]), mx = max(...add, 0); for (let j = 0; j < mx; j++) for (let i = 0; i < 6; i++) if (add[i] > j && e < E.length) R[E[e++]].goal = i + 1;
      let k = 0; for (const i of O) { const r = R[i], ch = r.goal !== (r.g > .5 ? r.kind : 0); if (ch) { r.dl = snap ? 0 : (this.dly ?? .5) * (k++ % 7 / 7 + Math.random() * .2); } }
    }
    if (snap || fresh) for (const r of R) { r.k = r.goal ? 0 : 1; r.g = r.goal ? 1 : 0; r.kind = r.goal || r.kind; r.gr = r.goal ? 0 : r.lt; r.a = r.b = r.c = r.av = r.bv = r.cv = 0; r.dl = 0; } this.wr = 1;
  }
  // 鍵のならび方：鍵がいちばん大きく見える、列と段の数をえらぶ（8＝4×2、15＝8と7、30＝10×3、60＝15×4）。はんぱな段は、まん中よせ
  _lay() { const n = this.o.rooms, W = BD.x1 - BD.x0, H = BD.y1 - BD.y0; let b = null; for (let c = 1; c <= 15; c++) { const r = ceil(n / c), s = min(W / c / 1.04, (H / r - .10) / 2.62, 1.52); if (!b || s > b.s + 1e-6) b = { cols: c, rows: r, s }; } const { cols, rows, s } = b, cw = W / cols, ch = H / rows, q = min(s * 1.06, cw / .70, 1.4), lo = (cols * rows - n) / 2; this.g = { n, cols, rows, cw, ch, s, q, lo, x: BD.x0 + cw / 2, y: BD.y1 - ch / 2 + .63 * s }; const S = this.C; if (S) { S.uCg.value.set(this.g.x, this.g.y, cw, ch); S.uCn.value.set(cols, rows, n, s); S.uCo.value = lo; S.uAc.value.z = n; } }
  _write(f) {
    const { g } = this, P = this.iP.array, A = this.iA.array, B = this.iB.array, S = this.C.uSt.value; for (let i = 0; i < g.n; i++) { const r = this.R[i], j = i * 4; if (f) { const rw = floor(i / g.cols); P[j] = g.x + (i % g.cols + (rw === g.rows - 1 ? g.lo : 0)) * g.cw; P[j + 1] = g.y - rw * g.ch; P[j + 2] = g.s; P[j + 3] = i; } A[j] = r.kind; A[j + 1] = smooth(0, 1, r.k); A[j + 2] = smooth(0, 1, r.g); A[j + 3] = r.gr; B[j] = r.a; B[j + 1] = r.b; B[j + 2] = r.c; B[j + 3] = g.q; S[i >> 2].setComponent(i & 3, r.k * r.k * (1 - .85 * r.gr)); }
    for (const a of [this.iA, this.iB]) { a.clearUpdateRanges?.(); a.needsUpdate = true; } if (f) { this.iP.needsUpdate = true; const n = g.n, big = n > 30; this.key.geometry = this.kgs[big ? 1 : 0]; this.keyR.geometry = this.shk.geometry = this.kgr[big ? 1 : 0]; for (const q of [...this.kgs, ...this.kgr, this.acr.geometry]) q.instanceCount = n; }
  }
  _rooms(dt) {
    let mv = 0; const v = this.sp * dt, w2 = 85, sw = dt > 0 ? min(dt, .033) : 0; for (const r of this.R) {
      if (r.dl > 0) { r.dl -= dt; mv = 1; } else if (!r.goal) { if (r.g > 0) { r.g = max(0, r.g - v * 1.3); mv = 1; } else if (r.k < 1) { r.k = min(1, r.k + v); mv = 1; if (r.k === 1) { r.av += (Math.random() - .5) * 2.6 + .5; r.bv += 1.1; } } } else { if (r.k > 0) { r.k = max(0, r.k - v * 1.3); mv = 1; } else if (r.g > 0 && r.kind !== r.goal) { r.g = max(0, r.g - v * 1.5); mv = 1; } else { if (!r.g) r.kind = r.goal; if (r.g < 1) { r.g = min(1, r.g + v); mv = 1; if (r.g === 1) { r.cv += (Math.random() - .5) * 3 + .6; r.bv += .8; } } } }
      const l = r.goal ? 0 : r.lt; if (abs(l - r.gr) > .001) { r.gr += clamp(l - r.gr, -dt * 5, dt * 1.35); mv = 1; } if (sw) for (const [p, q] of [['a', 'av'], ['b', 'bv'], ['c', 'cv']]) { if (r[p] || r[q]) { r[q] += (-w2 * r[p] - 2.6 * r[q]) * sw; r[p] += r[q] * sw; mv = 1; if (abs(r[p]) < 4e-4 && abs(r[q]) < 4e-3) r[p] = r[q] = 0; } }
    } return mv;
  }
  /* ── 月・天気・灯り ── */
  _apply() { const o = this.o, S = this.C, s = SEA(o.month); S.uSea.value = s; if (this.n0 !== o.rooms) { this.n0 = o.rooms; this._names(); if (this.R.length !== o.rooms) this._deal({}, 0, 1); this._lay(); this._write(1); } this._cal(); const w = o.wx, f = o.snow || w === 'yuki' ? 2 : w === 'ame' || w === 'arashi' ? 3 : s === 0 ? 0 : s === 2 ? 1 : -1; S.uFl.value.set(f, f === 2 ? 1 : f === 3 ? 1 : .42, f === 2 ? .085 : f === 3 ? .30 : f === 1 ? .20 : .11, f === 2 ? .9 : f === 3 ? (w === 'arashi' ? 17 : 12) : .8); this.fall && (this.fall.visible = f >= 0); this.nH = min(this.nH, 2); }
  _names(f) { if (this.nn === (this.o.rooms > 30 ? 60 : 30) && !f) return; this.nn = this.o.rooms > 30 ? 60 : 30; drawNames(this.cN, this.nn); this.tN.needsUpdate = true; }
  // 日めくりと、予約の画面
  _cal() { if (!this.cC) return; const o = this.o, h = o.tonight.hol ? 1 : 0, k = `${o.month}/${o.day}/${h}/${KEYS.map(q => o.tonight[q] || 0)}/${o.rooms}`; if (k === this.ck && !this.fonts) return; this.ck = k; const g = this.cC.getContext('2d'); drawCal({ getContext: () => g, width: 256, height: 295 }, o.month, clamp(o.day, 1, 31), h); screen(g, o); this.tC.needsUpdate = true; }
  _light() {
    const o = this.o, U = this.U, S = this.C, t = clamp(this.tod, 0, 3), i = min(2, floor(t)), f = t - i, A = TOD[i], B = TOD[i + 1], m = (a, b) => a.map((v, k) => lerp(v, b[k], f)), sn = o.snow || o.wx === 'yuki', gl = o.wx === 'kumori' || o.wx === 'ame' || o.wx === 'arashi' || o.wx === 'kiri' || sn ? 1 : 0, d = this.dk, s = SEA(o.month), day = max(0, 1 - t); let T = m(A.t, B.t), G = m(A.b, B.b), W = m(A.w, B.w); if (gl) { const l = (T[0] + T[1] + T[2]) / 3 * .5 + (G[0] + G[1] + G[2]) / 3 * .4; T = T.map(v => lerp(v, l * .9, .75)); G = G.map(v => lerp(v, l * 1.1, .7)); W = W.map((v, k) => v * (sn ? [1.0, 1.05, 1.2][k] : .75)); }
    const bt = this.pl.bad, bd = this.still || bt > 1.9 ? 0 : smooth(0, .10, bt) * (1 - smooth(.35, 1.8, bt)) * (.86 + .14 * sin(bt * 46)), fl = 1 - .50 * bd, wk = this.still ? 1 : (1 - d * .10 * max(0, sin(this.t * 1.7) * sin(this.t * .63 + 1))) * (1 - .52 * bd); if (bd) this.redo = max(this.redo, 2); const g = U.uG.value; g[0].set(.150, .105, .080).multiplyScalar(lerp(A.a, B.a, f) * (1 - .45 * d)); g[1].set(1.42, .80, .33).multiplyScalar(fl * (1 - .64 * d) * wk); g[2].set(1.10, .87, .62).multiplyScalar((1 - .70 * d) * wk * (1 - .12 * clamp(t - 2.3))); g[3].set(...W);
    const K = S.uSk.value; K[0].set(...T, 1); K[1].set(...G, 1); const lf = LEAF[s], lm = (W[0] + W[1] + W[2]) / 3, lk = lm * .95 + .012; K[2].set(...(sn ? [.70, .74, .82] : lf).map((v, k) => v * lk * (.6 + .4 * W[k] / max(lm, .01))), s === 3 && !sn ? .25 : 1); K[3].set(...(sn ? [.72, .76, .85] : GND[s]).map(v => v * lk * 1.2), 1); S.uWx.value.set(clamp(t - 1.4), sn ? 1 : 0, 0, clamp(t - .9) * .9 + .1); const c = S.uFc.value, q = S.uFl.value.x; if (q === 0) c.set(1.0 * lk + .02, .66 * lk + .012, .75 * lk + .016, .9); else if (q === 1) c.set(.80 * lk + .05, .16 * lk + .012, .06 * lk + .006, .95); else if (q === 2) c.set(.9 * lk + .10, .95 * lk + .11, 1.05 * lk + .14, .85); else c.set(.6 * lk + .05, .65 * lk + .06, .8 * lk + .08, .35); S.uScr.value.x = .85; U.uTn.value.x = 1.0; this.bth = 1.0;
  }
  /* ── カメラ ── */
  _view(k) {
    const a = this.aspect(); if (k === 'cho') { const h = max(3.25, 4.35 / a), p = [BOOK.x + .1, 6.3, 6.3], t = [BOOK.x, .1, BOOK.z - .02], d = Math.hypot(p[0] - t[0], p[1] - t[1], p[2] - t[2]); return [...p, ...t, h, d, 1.5]; } if (k === 'tel') { const h = max(3.2, 3.9 / a); return [-1.0, 3.5, 6.2, -2.75, .72, -1.3, h, 8.2, 1.7]; }
    if (k === 'kabe') { const h = max(10.3, 14.9 / a), y = max(4.75, 4.75 + (h - 10.3) * -.08); return [0, 5.0, 13, 0, y, ZB, h, 22, .7]; } const h = max(13.9, 14.9 / a), top = 10.2 + max(0, h - 14) * .10; return [0, 4.9, 17, 0, top - h / 2, ZB, h, D, .40]; }
  _cam(dt, snap) { const g = this._view(this.foc0); if (!this.cur || snap || this.still) this.cur = g; else { const k = 1 - Math.exp(-dt * 4.6); let d = 0; this.cur = this.cur.map((v, i) => { d = max(d, abs(g[i] - v)); return v + (g[i] - v) * k; }); if (d < .002) this.cur = g; else this.cm = 1; } const [px, py, pz, tx, ty, tz, h, d, a] = this.cur, L = Math.hypot(px - tx, py - ty, pz - tz), fov = 2 * Math.atan(h / 2 / L) * 180 / PI, z = L / D; this.setCam([px + this.yw * 4.6 * z, max(1.2, py + this.pt * 2.2 * z), pz - abs(this.yw) * .8 * z], [tx + this.yw * .5 * z, ty, tz], fov); this.foc.d = d; this.foc.a = a; this.foc.r = .0145; }
  resize(f) { if (!this.C || !this.g) return; this._cam(0, 1); void f; }
  /* さわった所の部屋 */
  pick(x, y) { const [o, d] = this.ray(x, y), t = (ZB + .3 - o[2]) / d[2], X = o[0] + d[0] * t, Y = o[1] + d[1] * t, g = this.g; const j = floor((g.y - Y) / g.ch + .24), i = floor((X - g.x) / g.cw + .5 - (j === g.rows - 1 ? g.lo : 0)); const k = j * g.cols + i; if (i < 0 || j < 0 || i >= g.cols || j >= g.rows || k >= g.n) return null; const r = this.R[k]; if (r && !this.still) { r.av += .9 * (Math.random() < .5 ? -1 : 1); r.cv += 1.1; r.bv += .7; this._wake(); } return k; }
  /* ── 1コマごと ── */
  tick(dt) {
    if (!this.C || !this.iP) return 0; let mv = 0; this.cm = 0; this._cam(dt); if (this._rooms(this.still && dt ? 9 : dt)) mv = 1; if (mv || this.wr) { this._write(this.wr); if (this.wr) { this.shD = 1; this.wr = 0; } } if (this.lw) { this.shD = 1; this.rfD = 1; } this.lw = mv; const S = this.C; for (const q of [...this.W8]) { q.t += dt; const k = min(1, q.t / q.s); q.f(k); mv = 1; if (k >= 1 && !q.x) { q.x = 1; this.W8 = this.W8.filter(z => z !== q); q.r(); } }
    const d2 = this.dk, dt2 = this.todT - this.tod; if (abs(dt2) > .002) { this.tod += this.still ? dt2 : clamp(dt2, -dt * 2.4, dt * 2.4); if (abs(dt2) > .05) mv = mv || 2; } const dd = this.o.dark - this.dk; if (abs(dd) > .001) { this.dk += this.still || !dt ? dd : clamp(dd, -dt * 1.4, dt * 1.4); } this._light(); this.nMax = d2 > .02 && !this.still ? 14 : 48; if (d2 > .02 && !this.still) this.redo = max(this.redo, 2);
    // 電話・呼び鈴・お代
    const P = this.pl, M = S.uMv.value, Q = S.uRi.value, on = !this.still; for (const k of ['phone', 'bell', 'coin', 'bad']) if (P[k] < 5) { P[k] += dt || .016; mv = mv || 1; } { const t = P.phone, e = on && t < 1.5 ? 1 : 0, b = e * (t % .75 < .5 ? 1 : 0) * smooth(1.5, 1.3, t); M[1].set(sin(t * 95) * .012 * b, abs(sin(t * 80)) * .020 * b, 0, sin(t * 88) * .020 * b); const r = t % .75; Q[0].set(TEL[0], TEL[2], .9 + r * 3.4, on && t < 1.5 ? smooth(0, .08, r) * (1 - smooth(.25, .75, r)) * .9 : 0); } { const t = P.bell; M[2].set(0, on && t < .3 ? -.035 * sin(min(1, t / .14) * PI) : 0, 0, 0); Q[1].set(BELL[0], BELL[2], .5 + t * 3.0, on && t < 1.1 ? (1 - smooth(.1, 1.1, t)) * 1.1 : 0); } { const t = P.coin, up = P.cn ? max(0, 1 - t / .30) : 0; M[4].set(0, P.cn ? up * up * 2.2 + (on && t > .30 && t < .5 ? sin((t - .30) / .2 * PI) * .10 : 0) : 99, 0, 0); if (P.cn && t > 4.6) { P.cn = 0; this.shD = 1; } Q[2].set(TRAY[0], TRAY[2], .3 + max(0, t - .3) * 2.6, on && P.cn && t > .3 && t < 1.2 ? (1 - smooth(.4, 1.2, t)) * .9 : 0); }
    // 柱時計：早回しのあいだは、針もまわる
    { const h = [6.5, 17.2, 19.4, 24.2], t = clamp(this.tod, 0, 3), i = min(2, floor(t)), H = lerp(h[i], h[i + 1], t - i); M[5].w = -H / 12 * TAU; M[6].w = -(H % 1) * TAU; } return mv === 1 || this.cm ? 1 : 0;
  }
}
/* 電話の数字のばん・時計の文字ばん（canvas） */
function* decal(c) {
  const g = c.getContext('2d'); g.clearRect(0, 0, c.width, c.height); g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillStyle = '#efe7d6'; g.beginPath(); g.arc(256, 256, 252, 0, TAU); g.fill(); g.strokeStyle = '#b9ae98'; g.lineWidth = 3; g.beginPath(); g.arc(256, 256, 236, 0, TAU); g.stroke(); for (let i = 0; i < 10; i++) { const a = (-62 - i * 28.5) * PI / 180, x = 256 + cos(a) * 186.5, y = 256 + sin(a) * 186.5; g.fillStyle = '#fbf6ea'; g.beginPath(); g.arc(x, y, 38, 0, TAU); g.fill(); g.fillStyle = i === 9 ? '#a8321f' : '#1b1512'; g.font = `700 50px ${FNT}`; g.fillText(String((i + 1) % 10), x, y + 2); if (i % 3 === 2) yield; } g.fillStyle = '#fffaf0'; g.beginPath(); g.arc(256, 256, 104, 0, TAU); g.fill(); g.fillStyle = '#5b2a1c'; g.font = `700 78px ${FNT}`; g.fillText('帳場', 256, 262); yield;
  g.save(); g.translate(768, 256); g.fillStyle = '#f1e7cf'; g.beginPath(); g.arc(0, 0, 254, 0, TAU); g.fill(); g.strokeStyle = '#5d4630'; g.lineWidth = 4; g.beginPath(); g.arc(0, 0, 238, 0, TAU); g.stroke(); for (let i = 0; i < 60; i++) { const a = i / 60 * TAU; g.strokeStyle = '#2a1d14'; g.lineWidth = i % 5 ? 2.5 : 7; g.beginPath(); g.moveTo(sin(a) * 236, -cos(a) * 236); g.lineTo(sin(a) * (i % 5 ? 224 : 214), -cos(a) * (i % 5 ? 224 : 214)); g.stroke(); } g.fillStyle = '#1b1512'; g.font = `700 50px ${FNT}`; let i = 0; for (const s of '十二,一,二,三,四,五,六,七,八,九,十,十一'.split(',')) { const a = i++ / 12 * TAU; g.fillText(s, sin(a) * 176, -cos(a) * 176, 60); if (i % 4 === 0) yield; } g.restore();
}
// 予約の画面：通り道ごとの組の数を、丸で
function screen(g, o) { const X = 0, Y = 296, W = 512, H = 344; g.fillStyle = '#10151a'; g.fillRect(X, Y, W, H); g.fillStyle = '#1b242b'; g.fillRect(X, Y, W, 54); g.textAlign = 'left'; g.textBaseline = 'middle'; g.fillStyle = '#e9dfc8'; g.font = `700 30px ${FNT}`; g.fillText('今夜の予約', X + 22, Y + 28); const css = v => '#' + v.toString(16).padStart(6, '0'), nm = { ota: '予約サイト', kai: '海外サイト', dai: '旅行会社', tel: '電話', hp: '自分の宿', joren: '常連さん' }; const n = KEYS.reduce((a, k) => a + (o.tonight[k] || 0), 0); g.textAlign = 'right'; g.fillText(`${n} / ${o.rooms}`, X + W - 22, Y + 28); g.textAlign = 'left'; KEYS.forEach((k, i) => { const y = Y + 80 + i * 45; g.fillStyle = css(COL[k]); g.fillRect(X + 20, y - 13, 9, 27); g.fillStyle = '#b9c2c4'; g.font = `500 23px ${FNT}`; g.fillText(nm[k], X + 40, y + 1); const q = o.tonight[k] || 0, s = min(24, 320 / max(q, 1)); g.fillStyle = css(COL[k]); for (let j = 0; j < q; j++) { g.beginPath(); g.arc(X + 176 + j * s, y, min(8.5, s * .40), 0, TAU); g.fill(); } }); }
void THREE; void u; void V3; void V4; void lineX; void TH;
